// GENERATED CODE - DO NOT MODIFY BY HAND

part of 'order_out.dart';

// **************************************************************************
// CopyWithGenerator
// **************************************************************************

abstract class _$OrderOutCWProxy {
  OrderOut cancellationReason(
    OrderOutCancellationReasonEnum? cancellationReason,
  );

  OrderOut cancelledAt(DateTime? cancelledAt);

  OrderOut createdAt(DateTime createdAt);

  OrderOut deliveryCharge(Money deliveryCharge);

  OrderOut gst(OrderGst gst);

  OrderOut id(String id);

  OrderOut items(List<OrderItemOut> items);

  OrderOut number(String number);

  OrderOut payment(PaymentSummaryOut? payment);

  OrderOut paymentExpiresAt(DateTime? paymentExpiresAt);

  OrderOut paymentMethod(OrderOutPaymentMethodEnum paymentMethod);

  OrderOut refundDue(bool refundDue);

  OrderOut shippingAddress(ShippingAddressOut shippingAddress);

  OrderOut status(OrderOutStatusEnum status);

  OrderOut subtotal(Money subtotal);

  OrderOut total(Money total);

  /// This function **does support** nullification of nullable fields. All `null` values passed to `non-nullable` fields will be ignored. You can also use `OrderOut(...).copyWith.fieldName(...)` to override fields one at a time with nullification support.
  ///
  /// Usage
  /// ```dart
  /// OrderOut(...).copyWith(id: 12, name: "My name")
  /// ````
  OrderOut call({
    OrderOutCancellationReasonEnum? cancellationReason,
    DateTime? cancelledAt,
    DateTime createdAt,
    Money deliveryCharge,
    OrderGst gst,
    String id,
    List<OrderItemOut> items,
    String number,
    PaymentSummaryOut? payment,
    DateTime? paymentExpiresAt,
    OrderOutPaymentMethodEnum paymentMethod,
    bool refundDue,
    ShippingAddressOut shippingAddress,
    OrderOutStatusEnum status,
    Money subtotal,
    Money total,
  });
}

/// Proxy class for `copyWith` functionality. This is a callable class and can be used as follows: `instanceOfOrderOut.copyWith(...)`. Additionally contains functions for specific fields e.g. `instanceOfOrderOut.copyWith.fieldName(...)`
class _$OrderOutCWProxyImpl implements _$OrderOutCWProxy {
  const _$OrderOutCWProxyImpl(this._value);

  final OrderOut _value;

  @override
  OrderOut cancellationReason(
    OrderOutCancellationReasonEnum? cancellationReason,
  ) => this(cancellationReason: cancellationReason);

  @override
  OrderOut cancelledAt(DateTime? cancelledAt) => this(cancelledAt: cancelledAt);

  @override
  OrderOut createdAt(DateTime createdAt) => this(createdAt: createdAt);

  @override
  OrderOut deliveryCharge(Money deliveryCharge) =>
      this(deliveryCharge: deliveryCharge);

  @override
  OrderOut gst(OrderGst gst) => this(gst: gst);

  @override
  OrderOut id(String id) => this(id: id);

  @override
  OrderOut items(List<OrderItemOut> items) => this(items: items);

  @override
  OrderOut number(String number) => this(number: number);

  @override
  OrderOut payment(PaymentSummaryOut? payment) => this(payment: payment);

  @override
  OrderOut paymentExpiresAt(DateTime? paymentExpiresAt) =>
      this(paymentExpiresAt: paymentExpiresAt);

  @override
  OrderOut paymentMethod(OrderOutPaymentMethodEnum paymentMethod) =>
      this(paymentMethod: paymentMethod);

  @override
  OrderOut refundDue(bool refundDue) => this(refundDue: refundDue);

  @override
  OrderOut shippingAddress(ShippingAddressOut shippingAddress) =>
      this(shippingAddress: shippingAddress);

  @override
  OrderOut status(OrderOutStatusEnum status) => this(status: status);

  @override
  OrderOut subtotal(Money subtotal) => this(subtotal: subtotal);

  @override
  OrderOut total(Money total) => this(total: total);

  @override
  /// This function **does support** nullification of nullable fields. All `null` values passed to `non-nullable` fields will be ignored. You can also use `OrderOut(...).copyWith.fieldName(...)` to override fields one at a time with nullification support.
  ///
  /// Usage
  /// ```dart
  /// OrderOut(...).copyWith(id: 12, name: "My name")
  /// ````
  OrderOut call({
    Object? cancellationReason = const $CopyWithPlaceholder(),
    Object? cancelledAt = const $CopyWithPlaceholder(),
    Object? createdAt = const $CopyWithPlaceholder(),
    Object? deliveryCharge = const $CopyWithPlaceholder(),
    Object? gst = const $CopyWithPlaceholder(),
    Object? id = const $CopyWithPlaceholder(),
    Object? items = const $CopyWithPlaceholder(),
    Object? number = const $CopyWithPlaceholder(),
    Object? payment = const $CopyWithPlaceholder(),
    Object? paymentExpiresAt = const $CopyWithPlaceholder(),
    Object? paymentMethod = const $CopyWithPlaceholder(),
    Object? refundDue = const $CopyWithPlaceholder(),
    Object? shippingAddress = const $CopyWithPlaceholder(),
    Object? status = const $CopyWithPlaceholder(),
    Object? subtotal = const $CopyWithPlaceholder(),
    Object? total = const $CopyWithPlaceholder(),
  }) {
    return OrderOut(
      cancellationReason: cancellationReason == const $CopyWithPlaceholder()
          ? _value.cancellationReason
          // ignore: cast_nullable_to_non_nullable
          : cancellationReason as OrderOutCancellationReasonEnum?,
      cancelledAt: cancelledAt == const $CopyWithPlaceholder()
          ? _value.cancelledAt
          // ignore: cast_nullable_to_non_nullable
          : cancelledAt as DateTime?,
      createdAt: createdAt == const $CopyWithPlaceholder()
          ? _value.createdAt
          // ignore: cast_nullable_to_non_nullable
          : createdAt as DateTime,
      deliveryCharge: deliveryCharge == const $CopyWithPlaceholder()
          ? _value.deliveryCharge
          // ignore: cast_nullable_to_non_nullable
          : deliveryCharge as Money,
      gst: gst == const $CopyWithPlaceholder()
          ? _value.gst
          // ignore: cast_nullable_to_non_nullable
          : gst as OrderGst,
      id: id == const $CopyWithPlaceholder()
          ? _value.id
          // ignore: cast_nullable_to_non_nullable
          : id as String,
      items: items == const $CopyWithPlaceholder()
          ? _value.items
          // ignore: cast_nullable_to_non_nullable
          : items as List<OrderItemOut>,
      number: number == const $CopyWithPlaceholder()
          ? _value.number
          // ignore: cast_nullable_to_non_nullable
          : number as String,
      payment: payment == const $CopyWithPlaceholder()
          ? _value.payment
          // ignore: cast_nullable_to_non_nullable
          : payment as PaymentSummaryOut?,
      paymentExpiresAt: paymentExpiresAt == const $CopyWithPlaceholder()
          ? _value.paymentExpiresAt
          // ignore: cast_nullable_to_non_nullable
          : paymentExpiresAt as DateTime?,
      paymentMethod: paymentMethod == const $CopyWithPlaceholder()
          ? _value.paymentMethod
          // ignore: cast_nullable_to_non_nullable
          : paymentMethod as OrderOutPaymentMethodEnum,
      refundDue: refundDue == const $CopyWithPlaceholder()
          ? _value.refundDue
          // ignore: cast_nullable_to_non_nullable
          : refundDue as bool,
      shippingAddress: shippingAddress == const $CopyWithPlaceholder()
          ? _value.shippingAddress
          // ignore: cast_nullable_to_non_nullable
          : shippingAddress as ShippingAddressOut,
      status: status == const $CopyWithPlaceholder()
          ? _value.status
          // ignore: cast_nullable_to_non_nullable
          : status as OrderOutStatusEnum,
      subtotal: subtotal == const $CopyWithPlaceholder()
          ? _value.subtotal
          // ignore: cast_nullable_to_non_nullable
          : subtotal as Money,
      total: total == const $CopyWithPlaceholder()
          ? _value.total
          // ignore: cast_nullable_to_non_nullable
          : total as Money,
    );
  }
}

extension $OrderOutCopyWith on OrderOut {
  /// Returns a callable class that can be used as follows: `instanceOfOrderOut.copyWith(...)` or like so:`instanceOfOrderOut.copyWith.fieldName(...)`.
  // ignore: library_private_types_in_public_api
  _$OrderOutCWProxy get copyWith => _$OrderOutCWProxyImpl(this);
}

// **************************************************************************
// JsonSerializableGenerator
// **************************************************************************

OrderOut _$OrderOutFromJson(Map<String, dynamic> json) => $checkedCreate(
  'OrderOut',
  json,
  ($checkedConvert) {
    $checkKeys(
      json,
      requiredKeys: const [
        'cancellation_reason',
        'cancelled_at',
        'created_at',
        'delivery_charge',
        'gst',
        'id',
        'items',
        'number',
        'payment',
        'payment_expires_at',
        'payment_method',
        'refund_due',
        'shipping_address',
        'status',
        'subtotal',
        'total',
      ],
    );
    final val = OrderOut(
      cancellationReason: $checkedConvert(
        'cancellation_reason',
        (v) => $enumDecodeNullable(_$OrderOutCancellationReasonEnumEnumMap, v),
      ),
      cancelledAt: $checkedConvert(
        'cancelled_at',
        (v) => v == null ? null : DateTime.parse(v as String),
      ),
      createdAt: $checkedConvert(
        'created_at',
        (v) => DateTime.parse(v as String),
      ),
      deliveryCharge: $checkedConvert(
        'delivery_charge',
        (v) => Money.fromJson(v as Map<String, dynamic>),
      ),
      gst: $checkedConvert(
        'gst',
        (v) => OrderGst.fromJson(v as Map<String, dynamic>),
      ),
      id: $checkedConvert('id', (v) => v as String),
      items: $checkedConvert(
        'items',
        (v) => (v as List<dynamic>)
            .map((e) => OrderItemOut.fromJson(e as Map<String, dynamic>))
            .toList(),
      ),
      number: $checkedConvert('number', (v) => v as String),
      payment: $checkedConvert(
        'payment',
        (v) => v == null
            ? null
            : PaymentSummaryOut.fromJson(v as Map<String, dynamic>),
      ),
      paymentExpiresAt: $checkedConvert(
        'payment_expires_at',
        (v) => v == null ? null : DateTime.parse(v as String),
      ),
      paymentMethod: $checkedConvert(
        'payment_method',
        (v) => $enumDecode(_$OrderOutPaymentMethodEnumEnumMap, v),
      ),
      refundDue: $checkedConvert('refund_due', (v) => v as bool),
      shippingAddress: $checkedConvert(
        'shipping_address',
        (v) => ShippingAddressOut.fromJson(v as Map<String, dynamic>),
      ),
      status: $checkedConvert(
        'status',
        (v) => $enumDecode(_$OrderOutStatusEnumEnumMap, v),
      ),
      subtotal: $checkedConvert(
        'subtotal',
        (v) => Money.fromJson(v as Map<String, dynamic>),
      ),
      total: $checkedConvert(
        'total',
        (v) => Money.fromJson(v as Map<String, dynamic>),
      ),
    );
    return val;
  },
  fieldKeyMap: const {
    'cancellationReason': 'cancellation_reason',
    'cancelledAt': 'cancelled_at',
    'createdAt': 'created_at',
    'deliveryCharge': 'delivery_charge',
    'paymentExpiresAt': 'payment_expires_at',
    'paymentMethod': 'payment_method',
    'refundDue': 'refund_due',
    'shippingAddress': 'shipping_address',
  },
);

Map<String, dynamic> _$OrderOutToJson(OrderOut instance) => <String, dynamic>{
  'cancellation_reason':
      _$OrderOutCancellationReasonEnumEnumMap[instance.cancellationReason],
  'cancelled_at': instance.cancelledAt?.toIso8601String(),
  'created_at': instance.createdAt.toIso8601String(),
  'delivery_charge': instance.deliveryCharge.toJson(),
  'gst': instance.gst.toJson(),
  'id': instance.id,
  'items': instance.items.map((e) => e.toJson()).toList(),
  'number': instance.number,
  'payment': instance.payment?.toJson(),
  'payment_expires_at': instance.paymentExpiresAt?.toIso8601String(),
  'payment_method': _$OrderOutPaymentMethodEnumEnumMap[instance.paymentMethod]!,
  'refund_due': instance.refundDue,
  'shipping_address': instance.shippingAddress.toJson(),
  'status': _$OrderOutStatusEnumEnumMap[instance.status]!,
  'subtotal': instance.subtotal.toJson(),
  'total': instance.total.toJson(),
};

const _$OrderOutCancellationReasonEnumEnumMap = {
  OrderOutCancellationReasonEnum.customer: 'customer',
  OrderOutCancellationReasonEnum.paymentFailed: 'payment_failed',
  OrderOutCancellationReasonEnum.paymentExpired: 'payment_expired',
  OrderOutCancellationReasonEnum.seller: 'seller',
  OrderOutCancellationReasonEnum.deliveryFailed: 'delivery_failed',
};

const _$OrderOutPaymentMethodEnumEnumMap = {
  OrderOutPaymentMethodEnum.cod: 'cod',
  OrderOutPaymentMethodEnum.online: 'online',
};

const _$OrderOutStatusEnumEnumMap = {
  OrderOutStatusEnum.pendingPayment: 'pending_payment',
  OrderOutStatusEnum.confirmed: 'confirmed',
  OrderOutStatusEnum.paid: 'paid',
  OrderOutStatusEnum.fulfilled: 'fulfilled',
  OrderOutStatusEnum.cancelled: 'cancelled',
  OrderOutStatusEnum.refunded: 'refunded',
  OrderOutStatusEnum.partiallyRefunded: 'partially_refunded',
};
