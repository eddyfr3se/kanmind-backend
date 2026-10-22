from django.db.models import Count, Prefetch, Q
from django.shortcuts import get_object_or_404
from rest_framework import generics, serializers, status
from rest_framework.exceptions import PermissionDenied
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from kanban_app.api.permissions import (
    CanEditOrDeleteTask,
    IsBoardOwnerOrMember,
    IsCommentAuthor,
    IsTaskBoardMember,
)
from kanban_app.api.serializers import (
    BoardCreateSerializer,
    BoardDetailSerializer,
    BoardListSerializer,
    BoardUpdateResponseSerializer,
    CommentSerializer,
    TaskCreateSerializer,
    TaskSerializer,
    TaskUpdateResponseSerializer,
    TaskUpdateSerializer,
)
from kanban_app.models import Board, Comment, Task


def get_board_queryset():
    """Load board counters together, without counting joined rows twice."""
    return Board.objects.annotate(
        member_count=Count("members", distinct=True),
        ticket_count=Count("tasks", distinct=True),
        tasks_to_do_count=Count(
            "tasks", filter=Q(tasks__status="to-do"), distinct=True,
        ),
        tasks_high_prio_count=Count(
            "tasks", filter=Q(tasks__priority="high"), distinct=True,
        ),
    )


def get_task_queryset():
    """Load assigned users and comment counts with each task."""
    return Task.objects.select_related(
        "assignee__profile", "reviewer__profile",
    ).annotate(comments_count=Count("comments"))


class BoardListCreateView(generics.ListCreateAPIView):
    """List owned or shared boards and create boards for the current user."""

    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        user = self.request.user
        return get_board_queryset().filter(
            Q(owner=user) | Q(members=user)
        ).distinct()

    def get_serializer_class(self):
        if self.request.method == "POST":
            return BoardCreateSerializer
        return BoardListSerializer

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        board = serializer.save(owner=request.user)
        board = self.get_queryset().get(pk=board.pk)
        response_serializer = BoardListSerializer(board)
        return Response(
            response_serializer.data,
            status=status.HTTP_201_CREATED,
        )


class BoardDetailView(generics.RetrieveUpdateDestroyAPIView):
    """Read, update or delete boards according to the user's board role."""

    queryset = Board.objects.select_related("owner__profile").prefetch_related(
        "members__profile",
        Prefetch("tasks", queryset=get_task_queryset()),
    )
    http_method_names = ["get", "patch", "delete", "head", "options"]
    permission_classes = [
        IsAuthenticated,
        IsBoardOwnerOrMember,
    ]

    def get_serializer_class(self):
        if self.request.method == "PATCH":
            return BoardCreateSerializer
        return BoardDetailSerializer

    def update(self, request, *args, **kwargs):
        board = self.get_object()
        serializer = self.get_serializer(
            board, data=request.data, partial=True
        )
        serializer.is_valid(raise_exception=True)
        self.perform_update(serializer)
        board = self.get_queryset().get(pk=board.pk)
        response_serializer = BoardUpdateResponseSerializer(board)
        return Response(response_serializer.data)


class AssignedTaskListView(generics.ListAPIView):
    """List tasks assigned to the current user."""

    serializer_class = TaskSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return get_task_queryset().filter(assignee=self.request.user)


class ReviewingTaskListView(generics.ListAPIView):
    """List tasks the current user is assigned to review."""

    serializer_class = TaskSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return get_task_queryset().filter(reviewer=self.request.user)


class TaskCreateView(generics.CreateAPIView):
    """Create tasks for members and record the current user as creator."""

    serializer_class = TaskCreateSerializer
    permission_classes = [IsAuthenticated]

    def get_board(self):
        board_id = serializers.IntegerField(min_value=1).run_validation(
            self.request.data.get("board")
        )
        return get_object_or_404(Board, pk=board_id)

    def create(self, request, *args, **kwargs):
        board = self.get_board()
        if not board.members.filter(id=request.user.id).exists():
            raise PermissionDenied("You must be a member of the board.")
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        task = serializer.save(creator=request.user)
        task = get_task_queryset().get(pk=task.pk)
        return Response(
            TaskSerializer(task).data,
            status=status.HTTP_201_CREATED,
        )


class TaskUpdateDeleteView(generics.RetrieveUpdateDestroyAPIView):
    """Apply separate permissions for task updates and deletion."""

    queryset = get_task_queryset()
    serializer_class = TaskUpdateSerializer
    permission_classes = [IsAuthenticated, CanEditOrDeleteTask]
    http_method_names = ["patch", "delete", "options"]

    def get_object(self):
        task_id = self.kwargs["pk"]
        if self.request.method == "DELETE":
            if not task_id.isascii() or not task_id.isdecimal():
                raise serializers.ValidationError({
                    "task_id": "A task ID must contain only digits."
                })
        return super().get_object()

    def update(self, request, *args, **kwargs):
        task = self.get_object()
        serializer = self.get_serializer(
            task, data=request.data, partial=True
        )
        serializer.is_valid(raise_exception=True)
        self.perform_update(serializer)
        response_serializer = TaskUpdateResponseSerializer(task)
        return Response(response_serializer.data)


class CommentListCreateView(generics.ListCreateAPIView):
    """List comments chronologically and create comments for board members."""

    serializer_class = CommentSerializer
    permission_classes = [IsAuthenticated, IsTaskBoardMember]
    http_method_names = ["get", "post", "head", "options"]

    def get_queryset(self):
        return Comment.objects.filter(
            task_id=self.kwargs["task_id"],
        ).select_related("author__profile").order_by("created_at", "id")

    def perform_create(self, serializer):
        serializer.save(
            task_id=self.kwargs["task_id"],
            author=self.request.user,
        )


class CommentDeleteView(generics.DestroyAPIView):
    """Let authors delete comments belonging to the task in the URL."""

    serializer_class = CommentSerializer
    permission_classes = [IsAuthenticated, IsCommentAuthor]
    http_method_names = ["delete", "options"]
    lookup_url_kwarg = "comment_id"

    def get_queryset(self):
        task = get_object_or_404(Task, pk=self.kwargs["task_id"])
        return Comment.objects.filter(task=task)
