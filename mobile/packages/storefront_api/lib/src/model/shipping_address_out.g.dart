// GENERATED CODE - DO NOT MODIFY BY HAND

part of 'shipping_address_out.dart';

// **************************************************************************
// CopyWithGenerator
// **************************************************************************

abstract class _$ShippingAddressOutCWProxy {
  ShippingAddressOut city(String city);

  ShippingAddressOut fullName(String fullName);

  ShippingAddressOut landmark(String? landmark);

  ShippingAddressOut line1(String line1);

  ShippingAddressOut line2(String? line2);

  ShippingAddressOut phone(String phone);

  ShippingAddressOut pincode(String pincode);

  ShippingAddressOut stateCode(String stateCode);

  ShippingAddressOut stateName(String stateName);

  /// This function **does support** nullification of nullable fields. All `null` values passed to `non-nullable` fields will be ignored. You can also use `ShippingAddressOut(...).copyWith.fieldName(...)` to override fields one at a time with nullification support.
  ///
  /// Usage
  /// ```dart
  /// ShippingAddressOut(...).copyWith(id: 12, name: "My name")
  /// ````
  ShippingAddressOut call({
    String city,
    String fullName,
    String? landmark,
    String line1,
    String? line2,
    String phone,
    String pincode,
    String stateCode,
    String stateName,
  });
}

/// Proxy class for `copyWith` functionality. This is a callable class and can be used as follows: `instanceOfShippingAddressOut.copyWith(...)`. Additionally contains functions for specific fields e.g. `instanceOfShippingAddressOut.copyWith.fieldName(...)`
class _$ShippingAddressOutCWProxyImpl implements _$ShippingAddressOutCWProxy {
  const _$ShippingAddressOutCWProxyImpl(this._value);

  final ShippingAddressOut _value;

  @override
  ShippingAddressOut city(String city) => this(city: city);

  @override
  ShippingAddressOut fullName(String fullName) => this(fullName: fullName);

  @override
  ShippingAddressOut landmark(String? landmark) => this(landmark: landmark);

  @override
  ShippingAddressOut line1(String line1) => this(line1: line1);

  @override
  ShippingAddressOut line2(String? line2) => this(line2: line2);

  @override
  ShippingAddressOut phone(String phone) => this(phone: phone);

  @override
  ShippingAddressOut pincode(String pincode) => this(pincode: pincode);

  @override
  ShippingAddressOut stateCode(String stateCode) => this(stateCode: stateCode);

  @override
  ShippingAddressOut stateName(String stateName) => this(stateName: stateName);

  @override
  /// This function **does support** nullification of nullable fields. All `null` values passed to `non-nullable` fields will be ignored. You can also use `ShippingAddressOut(...).copyWith.fieldName(...)` to override fields one at a time with nullification support.
  ///
  /// Usage
  /// ```dart
  /// ShippingAddressOut(...).copyWith(id: 12, name: "My name")
  /// ````
  ShippingAddressOut call({
    Object? city = const $CopyWithPlaceholder(),
    Object? fullName = const $CopyWithPlaceholder(),
    Object? landmark = const $CopyWithPlaceholder(),
    Object? line1 = const $CopyWithPlaceholder(),
    Object? line2 = const $CopyWithPlaceholder(),
    Object? phone = const $CopyWithPlaceholder(),
    Object? pincode = const $CopyWithPlaceholder(),
    Object? stateCode = const $CopyWithPlaceholder(),
    Object? stateName = const $CopyWithPlaceholder(),
  }) {
    return ShippingAddressOut(
      city: city == const $CopyWithPlaceholder()
          ? _value.city
          // ignore: cast_nullable_to_non_nullable
          : city as String,
      fullName: fullName == const $CopyWithPlaceholder()
          ? _value.fullName
          // ignore: cast_nullable_to_non_nullable
          : fullName as String,
      landmark: landmark == const $CopyWithPlaceholder()
          ? _value.landmark
          // ignore: cast_nullable_to_non_nullable
          : landmark as String?,
      line1: line1 == const $CopyWithPlaceholder()
          ? _value.line1
          // ignore: cast_nullable_to_non_nullable
          : line1 as String,
      line2: line2 == const $CopyWithPlaceholder()
          ? _value.line2
          // ignore: cast_nullable_to_non_nullable
          : line2 as String?,
      phone: phone == const $CopyWithPlaceholder()
          ? _value.phone
          // ignore: cast_nullable_to_non_nullable
          : phone as String,
      pincode: pincode == const $CopyWithPlaceholder()
          ? _value.pincode
          // ignore: cast_nullable_to_non_nullable
          : pincode as String,
      stateCode: stateCode == const $CopyWithPlaceholder()
          ? _value.stateCode
          // ignore: cast_nullable_to_non_nullable
          : stateCode as String,
      stateName: stateName == const $CopyWithPlaceholder()
          ? _value.stateName
          // ignore: cast_nullable_to_non_nullable
          : stateName as String,
    );
  }
}

extension $ShippingAddressOutCopyWith on ShippingAddressOut {
  /// Returns a callable class that can be used as follows: `instanceOfShippingAddressOut.copyWith(...)` or like so:`instanceOfShippingAddressOut.copyWith.fieldName(...)`.
  // ignore: library_private_types_in_public_api
  _$ShippingAddressOutCWProxy get copyWith =>
      _$ShippingAddressOutCWProxyImpl(this);
}

// **************************************************************************
// JsonSerializableGenerator
// **************************************************************************

ShippingAddressOut _$ShippingAddressOutFromJson(Map<String, dynamic> json) =>
    $checkedCreate(
      'ShippingAddressOut',
      json,
      ($checkedConvert) {
        $checkKeys(
          json,
          requiredKeys: const [
            'city',
            'full_name',
            'landmark',
            'line1',
            'line2',
            'phone',
            'pincode',
            'state_code',
            'state_name',
          ],
        );
        final val = ShippingAddressOut(
          city: $checkedConvert('city', (v) => v as String),
          fullName: $checkedConvert('full_name', (v) => v as String),
          landmark: $checkedConvert('landmark', (v) => v as String?),
          line1: $checkedConvert('line1', (v) => v as String),
          line2: $checkedConvert('line2', (v) => v as String?),
          phone: $checkedConvert('phone', (v) => v as String),
          pincode: $checkedConvert('pincode', (v) => v as String),
          stateCode: $checkedConvert('state_code', (v) => v as String),
          stateName: $checkedConvert('state_name', (v) => v as String),
        );
        return val;
      },
      fieldKeyMap: const {
        'fullName': 'full_name',
        'stateCode': 'state_code',
        'stateName': 'state_name',
      },
    );

Map<String, dynamic> _$ShippingAddressOutToJson(ShippingAddressOut instance) =>
    <String, dynamic>{
      'city': instance.city,
      'full_name': instance.fullName,
      'landmark': instance.landmark,
      'line1': instance.line1,
      'line2': instance.line2,
      'phone': instance.phone,
      'pincode': instance.pincode,
      'state_code': instance.stateCode,
      'state_name': instance.stateName,
    };
