from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated, AllowAny
from rest_framework.response import Response
from rest_framework import status
from django.shortcuts import get_object_or_404
from django.contrib.auth import get_user_model
from .models import Movie, Actor, CommitMovie, PhoneOTP
from .serializers import MovieSerializer, ActorSerializer, CommitMovieSerializer
from rest_framework.views import APIView
from rest_framework_simplejwt.tokens import RefreshToken

User = get_user_model()

# ==================================
# OTP AUTH
# ==================================
class RequestOTPView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        phone_number = request.data.get("phone_number")
        if not phone_number:
            return Response({"error": "Telefon raqam kiritilishi shart"}, status=status.HTTP_400_BAD_REQUEST)

        otp_obj, created = PhoneOTP.objects.get_or_create(phone_number=phone_number)
        code = otp_obj.generate_otp()

        print(f"{phone_number} uchun OTP: {code}")  # hozircha SMS o‘rnida

        return Response({"message": "OTP yuborildi"}, status=status.HTTP_200_OK)


class VerifyOTPView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        phone_number = request.data.get("phone_number")
        otp = request.data.get("otp")

        try:
            otp_obj = PhoneOTP.objects.get(phone_number=phone_number, otp=otp)
        except PhoneOTP.DoesNotExist:
            return Response({"error": "Noto‘g‘ri kod"}, status=status.HTTP_400_BAD_REQUEST)

        if not otp_obj.is_valid():
            return Response({"error": "Kod muddati tugagan"}, status=status.HTTP_400_BAD_REQUEST)

        otp_obj.is_verified = True
        otp_obj.save()

        # User bo‘lmasa yaratib qo‘yamiz
        user, created = User.objects.get_or_create(username=phone_number)

        # JWT token qaytaramiz
        refresh = RefreshToken.for_user(user)
        return Response({
            "refresh": str(refresh),
            "access": str(refresh.access_token),
            "message": "Muvaffaqiyatli tasdiqlandi"
        }, status=status.HTTP_200_OK)


# ==================================
# CommitMovie CRUD (faqat login user uchun)
# ==================================
@api_view(['GET', 'POST'])
@permission_classes([IsAuthenticated])
def commit_list_create(request):
    if request.method == 'GET':
        commits = CommitMovie.objects.filter(author=request.user)
        serializer = CommitMovieSerializer(commits, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)

    elif request.method == 'POST':
        serializer = CommitMovieSerializer(data=request.data)
        if serializer.is_valid(raise_exception=True):
            serializer.save(author=request.user)
            return Response(serializer.data, status=status.HTTP_201_CREATED)


@api_view(['PUT', 'DELETE'])
@permission_classes([IsAuthenticated])
def commit_update_delete(request, pk):
    commit = get_object_or_404(CommitMovie, pk=pk, author=request.user)

    if request.method == 'PUT':
        serializer = CommitMovieSerializer(commit, data=request.data)
        if serializer.is_valid(raise_exception=True):
            serializer.save()
            return Response(serializer.data, status=status.HTTP_200_OK)

    elif request.method == 'DELETE':
        commit.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)


# ==================================
# Movie va Actor GET (ochiq API)
# ==================================
@api_view(['GET'])
@permission_classes([AllowAny])
def movie_list(request):
    movies = Movie.objects.all()
    serializer = MovieSerializer(movies, many=True)
    return Response(serializer.data, status=status.HTTP_200_OK)


@api_view(['GET'])
@permission_classes([AllowAny])
def actor_list(request):
    actors = Actor.objects.all()
    serializer = ActorSerializer(actors, many=True)
    return Response(serializer.data, status=status.HTTP_200_OK)
