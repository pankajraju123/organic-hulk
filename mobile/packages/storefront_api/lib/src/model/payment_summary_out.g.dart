// GENERATED CODE - DO NOT MODIFY BY HAND

part of 'payment_summary_out.dart';

// **************************************************************************
// CopyWithGenerator
// **************************************************************************

abstract class _$PaymentSummaryOutCWProxy {
  PaymentSummaryOut amount(Money amount);

  PaymentSummaryOut id(String id);

  PaymentSummaryOut provider(PaymentSummaryOutProviderEnum provider);

  PaymentSummaryOut status(PaymentSummaryOutStatusEnum status);

  /// This function **does support** nullification of nullable fields. All `null` values passed to `non-nullable` fields will be ignored. You can also use `PaymentSummaryOut(...).copyWith.fieldName(...)` to override fields one at a time with nullification support.
  ///
  /// Usage
  /// ```dart
  /// PaymentSummaryOut(...).copyWith(id: 12, name: "My name")
  /// ````
  PaymentSummaryOut call({
    Money amount,
    String id,
    PaymentSummaryOutProviderEnum provider,
    PaymentSummaryOutStatusEnum status,
  });
}

/// Proxy class for `copyWith` functionality. This is a callable class and can be used as follows: `instanceOfPaymentSummaryOut.copyWith(...)`. Additionally contains functions for specific fields e.g. `instanceOfPaymentSummaryOut.copyWith.fieldName(...)`
class _$PaymentSummaryOutCWProxyImpl implements _$PaymentSummaryOutCWProxy {
  const _$PaymentSummaryOutCWProxyImpl(this._value);

  final PaymentSummaryOut _value;

  @override
  PaymentSummaryOut amount(Money amount) => this(amount: amount);

  @override
  PaymentSummaryOut id(String id) => this(id: id);

  @override
  PaymentSummaryOut provider(PaymentSummaryOutProviderEnum provider) =>
      this(provider: provider);

  @override
  PaymentSummaryOut status(PaymentSummaryOutStatusEnum status) =>
      this(status: status);

  @override
  /// This function **does support** nullification of nullable fields. All `null` values passed to `non-nullable` fields will be ignored. You can also use `PaymentSummaryOut(...).copyWith.fieldName(...)` to override fields one at a time with nullification support.
  ///
  /// Usage
  /// ```dart
  /// PaymentSummaryOut(...).copyWith(id: 12, name: "My name")
  /// ````
  PaymentSummaryOut call({
    Object? amount = const $CopyWithPlaceholder(),
    Object? id = const $CopyWithPlaceholder(),
    Object? provider = const $CopyWithPlaceholder(),
    Object? status = const $CopyWithPlaceholder(),
  }) {
    return PaymentSummaryOut(
      amount: amount == const $CopyWithPlaceholder()
          ? _value.amount
          // ignore: cast_nullable_to_non_nullable
          : amount as Money,
      id: id == const $CopyWithPlaceholder()
          ? _value.id
          // ignore: cast_nullable_to_non_nullable
          : id as String,
      provider: provider == const $CopyWithPlaceholder()
          ? _value.provider
          // ignore: cast_nullable_to_non_nullable
          : provider as PaymentSummaryOutProviderEnum,
      status: status == const $CopyWithPlaceholder()
          ? _value.status
          // ignore: cast_nullable_to_non_nullable
          : status as PaymentSummaryOutStatusEnum,
    );
  }
}

extension $PaymentSummaryOutCopyWith on PaymentSummaryOut {
  /// Returns a callable class that can be used as follows: `instanceOfPaymentSummaryOut.copyWith(...)` or like so:`instanceOfPaymentSummaryOut.copyWith.fieldName(...)`.
  // ignore: library_private_types_in_public_api
  _$PaymentSummaryOutCWProxy get copyWith =>
      _$PaymentSummaryOutCWProxyImpl(this);
}

// **************************************************************************
// JsonSerializableGenerator
// **************************************************************************

PaymentSummaryOut _$PaymentSummaryOutFromJson(Map<String, dynamic> json) =>
    $checkedCreate('PaymentSummaryOut', json, ($checkedConvert) {
      $checkKeys(
        json,
        requiredKeys: const ['amount', 'id', 'provider', 'status'],
      );
      final val = PaymentSummaryOut(
        amount: $checkedConvert(
          'amount',
          (v) => Money.fromJson(v as Map<String, dynamic>),
        ),
        id: $checkedConvert('id', (v) => v as String),
        provider: $checkedConvert(
          'provider',
          (v) => $enumDecode(_$PaymentSummaryOutProviderEnumEnumMap, v),
        ),
        status: $checkedConvert(
          'status',
          (v) => $enumDecode(_$PaymentSummaryOutStatusEnumEnumMap, v),
        ),
      );
      return val;
    });

Map<String, dynamic> _$PaymentSummaryOutToJson(PaymentSummaryOut instance) =>
    <String, dynamic>{
      'amount': instance.amount.toJson(),
      'id': instance.id,
      'provider': _$PaymentSummaryOutProviderEnumEnumMap[instance.provider]!,
      'status': _$PaymentSummaryOutStatusEnumEnumMap[instance.status]!,
    };

const _$PaymentSummaryOutProviderEnumEnumMap = {
  PaymentSummaryOutProviderEnum.cod: 'cod',
  PaymentSummaryOutProviderEnum.simulated: 'simulated',
  PaymentSummaryOutProviderEnum.razorpay: 'razorpay',
};

const _$PaymentSummaryOutStatusEnumEnumMap = {
  PaymentSummaryOutStatusEnum.requiresAction: 'requires_action',
  PaymentSummaryOutStatusEnum.processing: 'processing',
  PaymentSummaryOutStatusEnum.succeeded: 'succeeded',
  PaymentSummaryOutStatusEnum.failed: 'failed',
  PaymentSummaryOutStatusEnum.refunded: 'refunded',
  PaymentSummaryOutStatusEnum.partiallyRefunded: 'partially_refunded',
};
