// GENERATED CODE - DO NOT MODIFY BY HAND

part of 'place_order.dart';

// **************************************************************************
// CopyWithGenerator
// **************************************************************************

abstract class _$PlaceOrderCWProxy {
  PlaceOrder addressId(String addressId);

  PlaceOrder expectedTotal(Money expectedTotal);

  PlaceOrder paymentMethod(PlaceOrderPaymentMethodEnum paymentMethod);

  /// This function **does support** nullification of nullable fields. All `null` values passed to `non-nullable` fields will be ignored. You can also use `PlaceOrder(...).copyWith.fieldName(...)` to override fields one at a time with nullification support.
  ///
  /// Usage
  /// ```dart
  /// PlaceOrder(...).copyWith(id: 12, name: "My name")
  /// ````
  PlaceOrder call({
    String addressId,
    Money expectedTotal,
    PlaceOrderPaymentMethodEnum paymentMethod,
  });
}

/// Proxy class for `copyWith` functionality. This is a callable class and can be used as follows: `instanceOfPlaceOrder.copyWith(...)`. Additionally contains functions for specific fields e.g. `instanceOfPlaceOrder.copyWith.fieldName(...)`
class _$PlaceOrderCWProxyImpl implements _$PlaceOrderCWProxy {
  const _$PlaceOrderCWProxyImpl(this._value);

  final PlaceOrder _value;

  @override
  PlaceOrder addressId(String addressId) => this(addressId: addressId);

  @override
  PlaceOrder expectedTotal(Money expectedTotal) =>
      this(expectedTotal: expectedTotal);

  @override
  PlaceOrder paymentMethod(PlaceOrderPaymentMethodEnum paymentMethod) =>
      this(paymentMethod: paymentMethod);

  @override
  /// This function **does support** nullification of nullable fields. All `null` values passed to `non-nullable` fields will be ignored. You can also use `PlaceOrder(...).copyWith.fieldName(...)` to override fields one at a time with nullification support.
  ///
  /// Usage
  /// ```dart
  /// PlaceOrder(...).copyWith(id: 12, name: "My name")
  /// ````
  PlaceOrder call({
    Object? addressId = const $CopyWithPlaceholder(),
    Object? expectedTotal = const $CopyWithPlaceholder(),
    Object? paymentMethod = const $CopyWithPlaceholder(),
  }) {
    return PlaceOrder(
      addressId: addressId == const $CopyWithPlaceholder()
          ? _value.addressId
          // ignore: cast_nullable_to_non_nullable
          : addressId as String,
      expectedTotal: expectedTotal == const $CopyWithPlaceholder()
          ? _value.expectedTotal
          // ignore: cast_nullable_to_non_nullable
          : expectedTotal as Money,
      paymentMethod: paymentMethod == const $CopyWithPlaceholder()
          ? _value.paymentMethod
          // ignore: cast_nullable_to_non_nullable
          : paymentMethod as PlaceOrderPaymentMethodEnum,
    );
  }
}

extension $PlaceOrderCopyWith on PlaceOrder {
  /// Returns a callable class that can be used as follows: `instanceOfPlaceOrder.copyWith(...)` or like so:`instanceOfPlaceOrder.copyWith.fieldName(...)`.
  // ignore: library_private_types_in_public_api
  _$PlaceOrderCWProxy get copyWith => _$PlaceOrderCWProxyImpl(this);
}

// **************************************************************************
// JsonSerializableGenerator
// **************************************************************************

PlaceOrder _$PlaceOrderFromJson(Map<String, dynamic> json) => $checkedCreate(
  'PlaceOrder',
  json,
  ($checkedConvert) {
    $checkKeys(
      json,
      requiredKeys: const ['address_id', 'expected_total', 'payment_method'],
    );
    final val = PlaceOrder(
      addressId: $checkedConvert('address_id', (v) => v as String),
      expectedTotal: $checkedConvert(
        'expected_total',
        (v) => Money.fromJson(v as Map<String, dynamic>),
      ),
      paymentMethod: $checkedConvert(
        'payment_method',
        (v) => $enumDecode(_$PlaceOrderPaymentMethodEnumEnumMap, v),
      ),
    );
    return val;
  },
  fieldKeyMap: const {
    'addressId': 'address_id',
    'expectedTotal': 'expected_total',
    'paymentMethod': 'payment_method',
  },
);

Map<String, dynamic> _$PlaceOrderToJson(PlaceOrder instance) =>
    <String, dynamic>{
      'address_id': instance.addressId,
      'expected_total': instance.expectedTotal.toJson(),
      'payment_method':
          _$PlaceOrderPaymentMethodEnumEnumMap[instance.paymentMethod]!,
    };

const _$PlaceOrderPaymentMethodEnumEnumMap = {
  PlaceOrderPaymentMethodEnum.cod: 'cod',
  PlaceOrderPaymentMethodEnum.online: 'online',
};
