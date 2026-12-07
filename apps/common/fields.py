from unicodedata import category

from rest_framework import serializers


class PlainTextField(serializers.CharField):
    def to_internal_value(self, data):
        if not isinstance(data, str):
            self.fail("invalid")
        if any(category(character) == "Cc" for character in data):
            raise serializers.ValidationError("Caracteres de controle são inválidos.")
        return super().to_internal_value(data)
