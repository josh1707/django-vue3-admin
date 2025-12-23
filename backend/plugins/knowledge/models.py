from dvadmin.utils.models import CoreModel
from django.db import models

class KnowledgeBase(CoreModel):
    name = models.CharField(max_length=255, verbose_name="Name")
    description = models.TextField(verbose_name="Description", blank=True, null=True)
    status = models.BooleanField(default=True, verbose_name="Status")

    class Meta:
        db_table = "knowledge_base"
        verbose_name = "Knowledge Base"
        verbose_name_plural = verbose_name
        ordering = ("-create_datetime",)
        app_label = "knowledge"

class Document(CoreModel):
    STATUS_CHOICES = (
        (0, "Pending"),
        (1, "Processing"),
        (2, "Completed"),
        (3, "Failed"),
    )

    kb = models.ForeignKey(KnowledgeBase, on_delete=models.CASCADE, related_name="documents", verbose_name="Knowledge Base")
    file = models.FileField(upload_to="knowledge/documents/%Y/%m/%d/", verbose_name="File")
    filename = models.CharField(max_length=255, verbose_name="Filename")
    ext = models.CharField(max_length=50, verbose_name="Extension")
    status = models.IntegerField(choices=STATUS_CHOICES, default=0, verbose_name="Status")
    error_message = models.TextField(verbose_name="Error Message", blank=True, null=True)

    class Meta:
        db_table = "knowledge_document"
        verbose_name = "Document"
        verbose_name_plural = verbose_name
        ordering = ("-create_datetime",)
        app_label = "knowledge"

class DocumentChunk(CoreModel):
    document = models.ForeignKey(Document, on_delete=models.CASCADE, related_name="chunks", verbose_name="Document")
    content = models.TextField(verbose_name="Content")
    chunk_index = models.IntegerField(verbose_name="Chunk Index")
    # embedding is stored in Vector DB, but we might keep a reference or the ID here if needed.
    # We will use CoreModel's ID as the ID in ChromaDB.

    class Meta:
        db_table = "knowledge_document_chunk"
        verbose_name = "Document Chunk"
        verbose_name_plural = verbose_name
        ordering = ("chunk_index",)
        app_label = "knowledge"
