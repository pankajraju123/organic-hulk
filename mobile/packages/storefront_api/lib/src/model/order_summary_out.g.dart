// GENERATED CODE - DO NOT MODIFY BY HAND

part of 'order_summary_out.dart';

// **************************************************************************
// CopyWithGenerator
// **************************************************************************

abstract class _$OrderSummaryOutCWProxy {
  OrderSummaryOut createdAt(DateTime createdAt);

  OrderSummaryOut firstItemTitle(String firstItemTitle);

  OrderSummaryOut id(String id);

  OrderSummaryOut itemCount(int itemCount);

  OrderSummaryOut number(String number);

  OrderSummaryOut paymentExpiresAt(DateTime? paymentExpiresAt);

  OrderSummaryOut paymentMethod(OrderSummaryOutPaymentMethodEnum paymentMethod);

  OrderSummaryOut status(OrderSummaryOutStatusEnum status);

  OrderSummaryOut total(Money total);

  /// This function **does support** nullification of nullable fields. All `null` values passed to `non-nullable` fields will be ignored. You can also use `OrderSummaryOut(...).copyWith.fieldName(...)` to override fields one at a time with nullification support.
  ///
  /// Usage
  /// ```dart
  /// OrderSummaryOut(...).copyWith(id: 12, name: "My name")
  /// ````
  OrderSummaryOut call({
    DateTime createdAt,
    String firstItemTitle,
    String id,
    int itemCount,
    String number,
    DateTime? paymentExpiresAt,
    OrderSummaryOutPaymentMethodEnum paymentMethod,
    OrderSummaryOutStatusEnum status,
    Money total,
  });
}

/// Proxy class for `copyWith` functionality. This is a callable class and can be used as follows: `instanceOfOrderSummaryOut.copyWith(...)`. Additionally contains functions for specific fields e.g. `instanceOfOrderSummaryOut.copyWith.fieldName(...)`
class _$OrderSummaryOutCWProxyImpl implements _$OrderSummaryOutCWProxy {
  const _$OrderSummaryOutCWProxyImpl(this._value);

  final OrderSummaryOut _value;

  @override
  OrderSummaryOut createdAt(DateTime createdAt) => this(createdAt: createdAt);

  @override
  OrderSummaryOut firstItemTitle(String firstItemTitle) =>
      this(firstItemTitle: firstItemTitle);

  @override
  OrderSummaryOut id(String id) => this(id: id);

  @override
  OrderSummaryOut itemCount(int itemCount) => this(itemCount: itemCount);

  @override
  OrderSummaryOut number(String number) => this(number: number);

  @override
  OrderSummaryOut paymentExpiresAt(DateTime? paymentExpiresAt) =>
      this(paymentExpiresAt: paymentExpiresAt);

  @override
  OrderSummaryOut paymentMethod(
    OrderSummaryOutPaymentMethodEnum paymentMethod,
  ) => this(paymentMethod: paymentMethod);

  @override
  OrderSummaryOut status(OrderSummaryOutStatusEnum status) =>
      this(status: status);

  @override
  OrderSummaryOut total(Money total) => this(total: total);

  @override
  /// This function **does support** nullification of nullable fields. All `null` values passed to `non-nullable` fields will be ignored. You can also use `OrderSummaryOut(...).copyWith.fieldName(...)` to override fields one at a time with nullification support.
  ///
  /// Usage
  /// ```dart
  /// OrderSummaryOut(...).copyWith(id: 12, name: "My name")
  /// ````
  OrderSummaryOut call({
    Object? createdAt = const $CopyWithPlaceholder(),
    Object? firstItemTitle = const $CopyWithPlaceholder(),
    Object? id = const $CopyWithPlaceholder(),
    Object? itemCount = const $CopyWithPlaceholder(),
    Object? number = const $CopyWithPlaceholder(),
    Object? paymentExpiresAt = const $CopyWithPlaceholder(),
    Object? paymentMethod = const $CopyWithPlaceholder(),
    Object? status = const $CopyWithPlaceholder(),
    Object? total = const $CopyWithPlaceholder(),
  }) {
    return OrderSummaryOut(
      createdAt: createdAt == const $CopyWithPlaceholder()
          ? _value.createdAt
          // ignore: cast_nullable_to_non_nullable
          : createdAt as DateTime,
      firstItemTitle: firstItemTitle == const $CopyWithPlaceholder()
          ? _value.firstItemTitle
          // ignore: cast_nullable_to_non_nullable
          : firstItemTitle as String,
      id: id == const $CopyWithPlaceholder()
          ? _value.id
          // ignore: cast_nullable_to_non_nullable
          : id as String,
      itemCount: itemCount == const $CopyWithPlaceholder()
          ? _value.itemCount
          // ignore: cast_nullable_to_non_nullable
          : itemCount as int,
      number: number == const $CopyWithPlaceholder()
          ? _value.number
          // ignore: cast_nullable_to_non_nullable
          : number as String,
      paymentExpiresAt: paymentExpiresAt == const $CopyWithPlaceholder()
          ? _value.paymentExpiresAt
          // ignore: cast_nullable_to_non_nullable
          : paymentExpiresAt as DateTime?,
      paymentMethod: paymentMethod == const $CopyWithPlaceholder()
          ? _value.paymentMethod
          // ignore: cast_nullable_to_non_nullable
          : paymentMethod as OrderSummaryOutPaymentMethodEnum,
      status: status == const $CopyWithPlaceholder()
          ? _value.status
          // ignore: cast_nullable_to_non_nullable
          : status as OrderSummaryOutStatusEnum,
      total: total == const $CopyWithPlaceholder()
          ? _value.total
          // ignore: cast_nullable_to_non_nullable
          : total as Money,
    );
  }
}

extension $OrderSummaryOutCopyWith on OrderSummaryOut {
  /// Returns a callable class that can be used as follows: `instanceOfOrderSummaryOut.copyWith(...)` or like so:`instanceOfOrderSummaryOut.copyWith.fieldName(...)`.
  // ignore: library_private_types_in_public_api
  _$OrderSummaryOutCWProxy get copyWith => _$OrderSummaryOutCWProxyImpl(this);
}

// **************************************************************************
// JsonSerializableGenerator
// **************************************************************************

OrderSummaryOut _$OrderSummaryOutFromJson(Map<String, dynamic> json) =>
    $checkedCreate(
      'OrderSummaryOut',
      json,
      ($checkedConvert) {
        $checkKeys(
          json,
          requiredKeys: const [
            'created_at',
            'first_item_title',
            'id',
            'item_count',
            'number',
            'payment_expires_at',
            'payment_method',
            'status',
            'total',
          ],
        );
        final val = OrderSummaryOut(
          createdAt: $checkedConvert(
            'created_at',
            (v) => DateTime.parse(v as String),
          ),
          firstItemTitle: $checkedConvert(
            'first_item_title',
            (v) => v as String,
          ),
          id: $checkedConvert('id', (v) => v as String),
          itemCount: $checkedConvert('item_count', (v) => (v as num).toInt()),
          number: $checkedConvert('number', (v) => v as String),
          paymentExpiresAt: $checkedConvert(
            'payment_expires_at',
            (v) => v == null ? null : DateTime.parse(v as String),
          ),
          paymentMethod: $checkedConvert(
            'payment_method',
            (v) => $enumDecode(_$OrderSummaryOutPaymentMethodEnumEnumMap, v),
          ),
          status: $checkedConvert(
            'status',
            (v) => $enumDecode(_$OrderSummaryOutStatusEnumEnumMap, v),
          ),
          total: $checkedConvert(
            'total',
            (v) => Money.fromJson(v as Map<String, dynamic>),
          ),
        );
        return val;
      },
      fieldKeyMap: const {
        'createdAt': 'created_at',
        'firstItemTitle': 'first_item_title',
        'itemCount': 'item_count',
        'paymentExpiresAt': 'payment_expires_at',
        'paymentMethod': 'payment_method',
      },
    );

Map<String, dynamic> _$OrderSummaryOutToJson(OrderSummaryOut instance) =>
    <String, dynamic>{
      'created_at': instance.createdAt.toIso8601String(),
      'first_item_title': instance.firstItemTitle,
      'id': instance.id,
      'item_count': instance.itemCount,
      'number': instance.number,
      'payment_expires_at': instance.paymentExpiresAt?.toIso8601String(),
      'payment_method':
          _$OrderSummaryOutPaymentMethodEnumEnumMap[instance.paymentMethod]!,
      'status': _$OrderSummaryOutStatusEnumEnumMap[instance.status]!,
      'total': instance.total.toJson(),
    };

const _$OrderSummaryOutPaymentMethodEnumEnumMap = {
  OrderSummaryOutPaymentMethodEnum.cod: 'cod',
  OrderSummaryOutPaymentMethodEnum.online: 'online',
};

const _$OrderSummaryOutStatusEnumEnumMap = {
  OrderSummaryOutStatusEnum.pendingPayment: 'pending_payment',
  OrderSummaryOutStatusEnum.confirmed: 'confirmed',
  OrderSummaryOutStatusEnum.paid: 'paid',
  OrderSummaryOutStatusEnum.fulfilled: 'fulfilled',
  OrderSummaryOutStatusEnum.cancelled: 'cancelled',
  OrderSummaryOutStatusEnum.refunded: 'refunded',
  OrderSummaryOutStatusEnum.partiallyRefunded: 'partially_refunded',
};
