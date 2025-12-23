from dvadmin.utils.serializers import CustomModelSerializer
from .models import KnowledgeBase, Document, DocumentChunk

class KnowledgeBaseSerializer(CustomModelSerializer):
    class Meta:
        model = KnowledgeBase
        fields = "__all__"

class DocumentSerializer(CustomModelSerializer):
    class Meta:
        model = Document
        fields = "__all__"
        read_only_fields = ["filename", "ext", "status", "error_message"]

class DocumentChunkSerializer(CustomModelSerializer):
    class Meta:
        model = DocumentChunk
        fields = "__all__"
