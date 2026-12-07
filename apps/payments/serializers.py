from decimal import Decimal

from rest_framework import serializers

from apps.common.fields import PlainTextField


class SplitSerializer(serializers.Serializer):
    walletId = PlainTextField(max_length=80)
    fixedValue = serializers.DecimalField(
        max_digits=10, decimal_places=2, min_value=Decimal("0.01")
    )


class PaymentRequestSerializer(serializers.Serializer):
    value = serializers.DecimalField(max_digits=10, decimal_places=2, min_value=Decimal("0.01"))
    dueDate = serializers.DateField()
    split = SplitSerializer(many=True, allow_empty=False, max_length=10)

    def validate(self, attrs):
        splits = attrs["split"]
        if len({item["walletId"] for item in splits}) != len(splits):
            raise serializers.ValidationError({"split": ["Informe carteiras diferentes."]})
        if sum(item["fixedValue"] for item in splits) > attrs["value"]:
            raise serializers.ValidationError(
                {"split": ["Os repasses excedem o valor da cobrança."]}
            )
        return attrs


class PaymentResponseSerializer(serializers.Serializer):
    id = serializers.CharField()
    status = serializers.ChoiceField(choices=["PENDING"])
    externalReference = serializers.CharField()
    value = serializers.DecimalField(max_digits=10, decimal_places=2)
    netValue = serializers.DecimalField(max_digits=10, decimal_places=2)
    split = SplitSerializer(many=True)
    simulated = serializers.BooleanField()
