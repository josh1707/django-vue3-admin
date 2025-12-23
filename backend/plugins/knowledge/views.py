from dvadmin.utils.viewset import CustomModelViewSet
from .models import KnowledgeBase, Document, DocumentChunk
from .serializers import KnowledgeBaseSerializer, DocumentSerializer, DocumentChunkSerializer
from rest_framework.decorators import action
from rest_framework.response import Response
from dvadmin.utils.json_response import SuccessResponse, ErrorResponse
import os
import threading

# Import the processing logic (we will create this next)
from .utils import process_document, answer_question

class KnowledgeBaseViewSet(CustomModelViewSet):
    queryset = KnowledgeBase.objects.all()
    serializer_class = KnowledgeBaseSerializer

    @action(methods=["post"], detail=False)
    def chat(self, request):
        kb_id = request.data.get("kb_id")
        question = request.data.get("question")
        if not kb_id or not question:
            return ErrorResponse(msg="Missing kb_id or question")

        try:
            answer = answer_question(kb_id, question)
            return SuccessResponse(data={"answer": answer})
        except Exception as e:
            return ErrorResponse(msg=str(e))

class DocumentViewSet(CustomModelViewSet):
    queryset = Document.objects.all()
    serializer_class = DocumentSerializer

    def create(self, request, *args, **kwargs):
        # Handle file upload logic to populate filename/ext
        file_obj = request.FILES.get('file')
        if not file_obj:
            return ErrorResponse(msg="No file uploaded")

        kb_id = request.data.get('kb')
        if not kb_id:
             return ErrorResponse(msg="Knowledge Base ID required")

        filename = file_obj.name
        ext = os.path.splitext(filename)[1].lower()

        # Create instance but don't save to DB yet (handled by serializer usually, but we need extra fields)
        # Better to let serializer handle validation, then update extra fields in perform_create

        return super().create(request, *args, **kwargs)

    def perform_create(self, serializer):
        file_obj = self.request.FILES.get('file')
        filename = file_obj.name
        ext = os.path.splitext(filename)[1].lower()
        instance = serializer.save(filename=filename, ext=ext, status=0)

        # Trigger async processing
        threading.Thread(target=process_document, args=(instance.id,)).start()

class DocumentChunkViewSet(CustomModelViewSet):
    queryset = DocumentChunk.objects.all()
    serializer_class = DocumentChunkSerializer
