// GENERATED CODE - DO NOT MODIFY BY HAND

part of 'admin_order_summary.dart';

// **************************************************************************
// CopyWithGenerator
// **************************************************************************

abstract class _$AdminOrderSummaryCWProxy {
  AdminOrderSummary createdAt(DateTime createdAt);

  AdminOrderSummary customerEmail(String? customerEmail);

  AdminOrderSummary id(String id);

  AdminOrderSummary itemCount(int itemCount);

  AdminOrderSummary number(String number);

  AdminOrderSummary paymentMethod(
    AdminOrderSummaryPaymentMethodEnum paymentMethod,
  );

  AdminOrderSummary paymentStatus(String? paymentStatus);

  AdminOrderSummary status(String status);

  AdminOrderSummary total(Money total);

  /// This function **does support** nullification of nullable fields. All `null` values passed to `non-nullable` fields will be ignored. You can also use `AdminOrderSummary(...).copyWith.fieldName(...)` to override fields one at a time with nullification support.
  ///
  /// Usage
  /// ```dart
  /// AdminOrderSummary(...).copyWith(id: 12, name: "My name")
  /// ````
  AdminOrderSummary call({
    DateTime createdAt,
    String? customerEmail,
    String id,
    int itemCount,
    String number,
    AdminOrderSummaryPaymentMethodEnum paymentMethod,
    String? paymentStatus,
    String status,
    Money total,
  });
}

/// Proxy class for `copyWith` functionality. This is a callable class and can be used as follows: `instanceOfAdminOrderSummary.copyWith(...)`. Additionally contains functions for specific fields e.g. `instanceOfAdminOrderSummary.copyWith.fieldName(...)`
class _$AdminOrderSummaryCWProxyImpl implements _$AdminOrderSummaryCWProxy {
  const _$AdminOrderSummaryCWProxyImpl(this._value);

  final AdminOrderSummary _value;

  @override
  AdminOrderSummary createdAt(DateTime createdAt) => this(createdAt: createdAt);

  @override
  AdminOrderSummary customerEmail(String? customerEmail) =>
      this(customerEmail: customerEmail);

  @override
  AdminOrderSummary id(String id) => this(id: id);

  @override
  AdminOrderSummary itemCount(int itemCount) => this(itemCount: itemCount);

  @override
  AdminOrderSummary number(String number) => this(number: number);

  @override
  AdminOrderSummary paymentMethod(
    AdminOrderSummaryPaymentMethodEnum paymentMethod,
  ) => this(paymentMethod: paymentMethod);

  @override
  AdminOrderSummary paymentStatus(String? paymentStatus) =>
      this(paymentStatus: paymentStatus);

  @override
  AdminOrderSummary status(String status) => this(status: status);

  @override
  AdminOrderSummary total(Money total) => this(total: total);

  @override
  /// This function **does support** nullification of nullable fields. All `null` values passed to `non-nullable` fields will be ignored. You can also use `AdminOrderSummary(...).copyWith.fieldName(...)` to override fields one at a time with nullification support.
  ///
  /// Usage
  /// ```dart
  /// AdminOrderSummary(...).copyWith(id: 12, name: "My name")
  /// ````
  AdminOrderSummary call({
    Object? createdAt = const $CopyWithPlaceholder(),
    Object? customerEmail = const $CopyWithPlaceholder(),
    Object? id = const $CopyWithPlaceholder(),
    Object? itemCount = const $CopyWithPlaceholder(),
    Object? number = const $CopyWithPlaceholder(),
    Object? paymentMethod = const $CopyWithPlaceholder(),
    Object? paymentStatus = const $CopyWithPlaceholder(),
    Object? status = const $CopyWithPlaceholder(),
    Object? total = const $CopyWithPlaceholder(),
  }) {
    return AdminOrderSummary(
      createdAt: createdAt == const $CopyWithPlaceholder()
          ? _value.createdAt
          // ignore: cast_nullable_to_non_nullable
          : createdAt as DateTime,
      customerEmail: customerEmail == const $CopyWithPlaceholder()
          ? _value.customerEmail
          // ignore: cast_nullable_to_non_nullable
          : customerEmail as String?,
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
      paymentMethod: paymentMethod == const $CopyWithPlaceholder()
          ? _value.paymentMethod
          // ignore: cast_nullable_to_non_nullable
          : paymentMethod as AdminOrderSummaryPaymentMethodEnum,
      paymentStatus: paymentStatus == const $CopyWithPlaceholder()
          ? _value.paymentStatus
          // ignore: cast_nullable_to_non_nullable
          : paymentStatus as String?,
      status: status == const $CopyWithPlaceholder()
          ? _value.status
          // ignore: cast_nullable_to_non_nullable
          : status as String,
      total: total == const $CopyWithPlaceholder()
          ? _value.total
          // ignore: cast_nullable_to_non_nullable
          : total as Money,
    );
  }
}

extension $AdminOrderSummaryCopyWith on AdminOrderSummary {
  /// Returns a callable class that can be used as follows: `instanceOfAdminOrderSummary.copyWith(...)` or like so:`instanceOfAdminOrderSummary.copyWith.fieldName(...)`.
  // ignore: library_private_types_in_public_api
  _$AdminOrderSummaryCWProxy get copyWith =>
      _$AdminOrderSummaryCWProxyImpl(this);
}

// **************************************************************************
// JsonSerializableGenerator
// **************************************************************************

AdminOrderSummary _$AdminOrderSummaryFromJson(Map<String, dynamic> json) =>
    $checkedCreate(
      'AdminOrderSummary',
      json,
      ($checkedConvert) {
        $checkKeys(
          json,
          requiredKeys: const [
            'created_at',
            'customer_email',
            'id',
            'item_count',
            'number',
            'payment_method',
            'payment_status',
            'status',
            'total',
          ],
        );
        final val = AdminOrderSummary(
          createdAt: $checkedConvert(
            'created_at',
            (v) => DateTime.parse(v as String),
          ),
          customerEmail: $checkedConvert('customer_email', (v) => v as String?),
          id: $checkedConvert('id', (v) => v as String),
          itemCount: $checkedConvert('item_count', (v) => (v as num).toInt()),
          number: $checkedConvert('number', (v) => v as String),
          paymentMethod: $checkedConvert(
            'payment_method',
            (v) => $enumDecode(_$AdminOrderSummaryPaymentMethodEnumEnumMap, v),
          ),
          paymentStatus: $checkedConvert('payment_status', (v) => v as String?),
          status: $checkedConvert('status', (v) => v as String),
          total: $checkedConvert(
            'total',
            (v) => Money.fromJson(v as Map<String, dynamic>),
          ),
        );
        return val;
      },
      fieldKeyMap: const {
        'createdAt': 'created_at',
        'customerEmail': 'customer_email',
        'itemCount': 'item_count',
        'paymentMethod': 'payment_method',
        'paymentStatus': 'payment_status',
      },
    );

Map<String, dynamic> _$AdminOrderSummaryToJson(AdminOrderSummary instance) =>
    <String, dynamic>{
      'created_at': instance.createdAt.toIso8601String(),
      'customer_email': instance.customerEmail,
      'id': instance.id,
      'item_count': instance.itemCount,
      'number': instance.number,
      'payment_method':
          _$AdminOrderSummaryPaymentMethodEnumEnumMap[instance.paymentMethod]!,
      'payment_status': instance.paymentStatus,
      'status': instance.status,
      'total': instance.total.toJson(),
    };

const _$AdminOrderSummaryPaymentMethodEnumEnumMap = {
  AdminOrderSummaryPaymentMethodEnum.cod: 'cod',
  AdminOrderSummaryPaymentMethodEnum.online: 'online',
};
