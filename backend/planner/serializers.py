from datetime import datetime

from rest_framework import serializers


class PlanSerializer(serializers.Serializer):
    origin = serializers.CharField(max_length=300)
    destination = serializers.CharField(max_length=300)
    departureTime = serializers.CharField()
    loadWeightLb = serializers.FloatField(min_value=1, max_value=80000)
    intervalMiles = serializers.ChoiceField(choices=(10, 25, 50), default=25)

    def validate_departureTime(self, value):
        try:
            departure = datetime.fromisoformat(value)
        except ValueError as error:
            raise serializers.ValidationError("departureTime must be ISO 8601 with an offset") from error
        if departure.tzinfo is None:
            raise serializers.ValidationError("departureTime must include a timezone offset")
        return departure
