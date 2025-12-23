from rest_framework.routers import DefaultRouter
from .views import KnowledgeBaseViewSet, DocumentViewSet, DocumentChunkViewSet

router = DefaultRouter()
router.register(r'base', KnowledgeBaseViewSet)
router.register(r'document', DocumentViewSet)
router.register(r'chunk', DocumentChunkViewSet)

urlpatterns = router.urls
