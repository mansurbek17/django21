from rest_framework import serializers
from .models import Movie, Actor, CommitMovie

class ActorSerializer(serializers.ModelSerializer):
    class Meta:
        model = Actor
        fields = ['id', 'name', 'birthdate']

class MovieSerializer(serializers.ModelSerializer):
    actor = ActorSerializer(many=True, read_only=True)
    class Meta:
        model = Movie
        fields = ['id', 'name', 'year', 'photo', 'genre', 'actor']

class CommitMovieSerializer(serializers.ModelSerializer):
    class Meta:
        model = CommitMovie
        fields = ['id', 'title', 'movie', 'create_ed', 'update_ed']
class LoginSerializer(serializers.Serializer):
    phone_number = serializers.CharField()
    password = serializers.CharField(write_only=True)

    def validate(self, attrs):
        phone_number = attrs.get("phone_number")
        password = attrs.get("password")

        # Custom backend orqali tekshiramiz
        user = authenticate(phone_number=phone_number, password=password)

        if not user:
            raise serializers.ValidationError({
                "success": False,
                "detail": "Telefon raqam yoki parol xato!"
            })

        attrs["user"] = user
        return attrs
