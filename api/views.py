import logging
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from django.utils import timezone

# Get the frontend logger
frontend_logger = logging.getLogger('frontend')
dashboard_logger = logging.getLogger('dashboard')

class FrontendLogView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        try:
            logs = request.data.get('logs', [])
            
            for log_entry in logs:
                level = log_entry.get('level', 'INFO').upper()
                message = log_entry.get('message', '')
                context = log_entry.get('context', {})
                
                # Add user information to context
                context.update({
                    'user_id': request.user.id,
                    'username': request.user.username,
                    'timestamp': timezone.now().isoformat()
                })
                
                # Map level string to logging method
                log_method = getattr(frontend_logger, level.lower(), frontend_logger.info)
                log_method(f"{message}", extra={'context': context})

            return Response({'status': 'success'}, status=status.HTTP_200_OK)
            
        except Exception as e:
            frontend_logger.error(f"Error processing frontend logs: {str(e)}")
            return Response(
                {'status': 'error', 'message': str(e)},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )
