from rest_framework import serializers
from .models import PaymentRecord


class PaymentRecordSerializer(serializers.ModelSerializer):
    card_number = serializers.CharField(write_only=False)
    card_holder = serializers.CharField(write_only=False)

    class Meta:
        model = PaymentRecord
        fields = ['id', 'owner', 'card_number', 'card_holder', 'amount', 'currency', 'created_at']
        read_only_fields = ['owner', 'created_at']

    def to_representation(self, instance):
        """Mask card number for display — never expose full number in API response."""
        data = super().to_representation(instance)
        card = instance.card_number
        # Show only last 4 digits: **** **** **** 1111
        data['card_number'] = '**** **** **** ' + card[-4:] if len(card) >= 4 else '****'
        return data

    def create(self, validated_data):
        instance = PaymentRecord(owner=validated_data['owner'])
        instance.card_number = validated_data['card_number']   # auto-encrypts
        instance.card_holder = validated_data['card_holder']   # auto-encrypts
        instance.amount = validated_data['amount']
        instance.currency = validated_data.get('currency', 'PHP')
        instance.save()
        return instance
