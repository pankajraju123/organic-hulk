// GENERATED CODE - DO NOT MODIFY BY HAND

part of 'payment_session_out.dart';

// **************************************************************************
// CopyWithGenerator
// **************************************************************************

abstract class _$PaymentSessionOutCWProxy {
  PaymentSessionOut amount(Money amount);

  PaymentSessionOut checkoutUrl(String? checkoutUrl);

  PaymentSessionOut expiresAt(DateTime expiresAt);

  PaymentSessionOut orderId(String orderId);

  PaymentSessionOut orderNumber(String orderNumber);

  PaymentSessionOut paymentId(String paymentId);

  PaymentSessionOut provider(PaymentSessionOutProviderEnum provider);

  PaymentSessionOut providerOrderId(String providerOrderId);

  PaymentSessionOut razorpayKeyId(String? razorpayKeyId);

  PaymentSessionOut status(PaymentSessionOutStatusEnum status);

  /// This function **does support** nullification of nullable fields. All `null` values passed to `non-nullable` fields will be ignored. You can also use `PaymentSessionOut(...).copyWith.fieldName(...)` to override fields one at a time with nullification support.
  ///
  /// Usage
  /// ```dart
  /// PaymentSessionOut(...).copyWith(id: 12, name: "My name")
  /// ````
  PaymentSessionOut call({
    Money amount,
    String? checkoutUrl,
    DateTime expiresAt,
    String orderId,
    String orderNumber,
    String paymentId,
    PaymentSessionOutProviderEnum provider,
    String providerOrderId,
    String? razorpayKeyId,
    PaymentSessionOutStatusEnum status,
  });
}

/// Proxy class for `copyWith` functionality. This is a callable class and can be used as follows: `instanceOfPaymentSessionOut.copyWith(...)`. Additionally contains functions for specific fields e.g. `instanceOfPaymentSessionOut.copyWith.fieldName(...)`
class _$PaymentSessionOutCWProxyImpl implements _$PaymentSessionOutCWProxy {
  const _$PaymentSessionOutCWProxyImpl(this._value);

  final PaymentSessionOut _value;

  @override
  PaymentSessionOut amount(Money amount) => this(amount: amount);

  @override
  PaymentSessionOut checkoutUrl(String? checkoutUrl) =>
      this(checkoutUrl: checkoutUrl);

  @override
  PaymentSessionOut expiresAt(DateTime expiresAt) => this(expiresAt: expiresAt);

  @override
  PaymentSessionOut orderId(String orderId) => this(orderId: orderId);

  @override
  PaymentSessionOut orderNumber(String orderNumber) =>
      this(orderNumber: orderNumber);

  @override
  PaymentSessionOut paymentId(String paymentId) => this(paymentId: paymentId);

  @override
  PaymentSessionOut provider(PaymentSessionOutProviderEnum provider) =>
      this(provider: provider);

  @override
  PaymentSessionOut providerOrderId(String providerOrderId) =>
      this(providerOrderId: providerOrderId);

  @override
  PaymentSessionOut razorpayKeyId(String? razorpayKeyId) =>
      this(razorpayKeyId: razorpayKeyId);

  @override
  PaymentSessionOut status(PaymentSessionOutStatusEnum status) =>
      this(status: status);

  @override
  /// This function **does support** nullification of nullable fields. All `null` values passed to `non-nullable` fields will be ignored. You can also use `PaymentSessionOut(...).copyWith.fieldName(...)` to override fields one at a time with nullification support.
  ///
  /// Usage
  /// ```dart
  /// PaymentSessionOut(...).copyWith(id: 12, name: "My name")
  /// ````
  PaymentSessionOut call({
    Object? amount = const $CopyWithPlaceholder(),
    Object? checkoutUrl = const $CopyWithPlaceholder(),
    Object? expiresAt = const $CopyWithPlaceholder(),
    Object? orderId = const $CopyWithPlaceholder(),
    Object? orderNumber = const $CopyWithPlaceholder(),
    Object? paymentId = const $CopyWithPlaceholder(),
    Object? provider = const $CopyWithPlaceholder(),
    Object? providerOrderId = const $CopyWithPlaceholder(),
    Object? razorpayKeyId = const $CopyWithPlaceholder(),
    Object? status = const $CopyWithPlaceholder(),
  }) {
    return PaymentSessionOut(
      amount: amount == const $CopyWithPlaceholder()
          ? _value.amount
          // ignore: cast_nullable_to_non_nullable
          : amount as Money,
      checkoutUrl: checkoutUrl == const $CopyWithPlaceholder()
          ? _value.checkoutUrl
          // ignore: cast_nullable_to_non_nullable
          : checkoutUrl as String?,
      expiresAt: expiresAt == const $CopyWithPlaceholder()
          ? _value.expiresAt
          // ignore: cast_nullable_to_non_nullable
          : expiresAt as DateTime,
      orderId: orderId == const $CopyWithPlaceholder()
          ? _value.orderId
          // ignore: cast_nullable_to_non_nullable
          : orderId as String,
      orderNumber: orderNumber == const $CopyWithPlaceholder()
          ? _value.orderNumber
          // ignore: cast_nullable_to_non_nullable
          : orderNumber as String,
      paymentId: paymentId == const $CopyWithPlaceholder()
          ? _value.paymentId
          // ignore: cast_nullable_to_non_nullable
          : paymentId as String,
      provider: provider == const $CopyWithPlaceholder()
          ? _value.provider
          // ignore: cast_nullable_to_non_nullable
          : provider as PaymentSessionOutProviderEnum,
      providerOrderId: providerOrderId == const $CopyWithPlaceholder()
          ? _value.providerOrderId
          // ignore: cast_nullable_to_non_nullable
          : providerOrderId as String,
      razorpayKeyId: razorpayKeyId == const $CopyWithPlaceholder()
          ? _value.razorpayKeyId
          // ignore: cast_nullable_to_non_nullable
          : razorpayKeyId as String?,
      status: status == const $CopyWithPlaceholder()
          ? _value.status
          // ignore: cast_nullable_to_non_nullable
          : status as PaymentSessionOutStatusEnum,
    );
  }
}

extension $PaymentSessionOutCopyWith on PaymentSessionOut {
  /// Returns a callable class that can be used as follows: `instanceOfPaymentSessionOut.copyWith(...)` or like so:`instanceOfPaymentSessionOut.copyWith.fieldName(...)`.
  // ignore: library_private_types_in_public_api
  _$PaymentSessionOutCWProxy get copyWith =>
      _$PaymentSessionOutCWProxyImpl(this);
}

// **************************************************************************
// JsonSerializableGenerator
// **************************************************************************

PaymentSessionOut _$PaymentSessionOutFromJson(
  Map<String, dynamic> json,
) => $checkedCreate(
  'PaymentSessionOut',
  json,
  ($checkedConvert) {
    $checkKeys(
      json,
      requiredKeys: const [
        'amount',
        'checkout_url',
        'expires_at',
        'order_id',
        'order_number',
        'payment_id',
        'provider',
        'provider_order_id',
        'razorpay_key_id',
        'status',
      ],
    );
    final val = PaymentSessionOut(
      amount: $checkedConvert(
        'amount',
        (v) => Money.fromJson(v as Map<String, dynamic>),
      ),
      checkoutUrl: $checkedConvert('checkout_url', (v) => v as String?),
      expiresAt: $checkedConvert(
        'expires_at',
        (v) => DateTime.parse(v as String),
      ),
      orderId: $checkedConvert('order_id', (v) => v as String),
      orderNumber: $checkedConvert('order_number', (v) => v as String),
      paymentId: $checkedConvert('payment_id', (v) => v as String),
      provider: $checkedConvert(
        'provider',
        (v) => $enumDecode(_$PaymentSessionOutProviderEnumEnumMap, v),
      ),
      providerOrderId: $checkedConvert('provider_order_id', (v) => v as String),
      razorpayKeyId: $checkedConvert('razorpay_key_id', (v) => v as String?),
      status: $checkedConvert(
        'status',
        (v) => $enumDecode(_$PaymentSessionOutStatusEnumEnumMap, v),
      ),
    );
    return val;
  },
  fieldKeyMap: const {
    'checkoutUrl': 'checkout_url',
    'expiresAt': 'expires_at',
    'orderId': 'order_id',
    'orderNumber': 'order_number',
    'paymentId': 'payment_id',
    'providerOrderId': 'provider_order_id',
    'razorpayKeyId': 'razorpay_key_id',
  },
);

Map<String, dynamic> _$PaymentSessionOutToJson(PaymentSessionOut instance) =>
    <String, dynamic>{
      'amount': instance.amount.toJson(),
      'checkout_url': instance.checkoutUrl,
      'expires_at': instance.expiresAt.toIso8601String(),
      'order_id': instance.orderId,
      'order_number': instance.orderNumber,
      'payment_id': instance.paymentId,
      'provider': _$PaymentSessionOutProviderEnumEnumMap[instance.provider]!,
      'provider_order_id': instance.providerOrderId,
      'razorpay_key_id': instance.razorpayKeyId,
      'status': _$PaymentSessionOutStatusEnumEnumMap[instance.status]!,
    };

const _$PaymentSessionOutProviderEnumEnumMap = {
  PaymentSessionOutProviderEnum.simulated: 'simulated',
  PaymentSessionOutProviderEnum.razorpay: 'razorpay',
};

const _$PaymentSessionOutStatusEnumEnumMap = {
  PaymentSessionOutStatusEnum.requiresAction: 'requires_action',
  PaymentSessionOutStatusEnum.processing: 'processing',
  PaymentSessionOutStatusEnum.succeeded: 'succeeded',
  PaymentSessionOutStatusEnum.failed: 'failed',
  PaymentSessionOutStatusEnum.refunded: 'refunded',
  PaymentSessionOutStatusEnum.partiallyRefunded: 'partially_refunded',
};
