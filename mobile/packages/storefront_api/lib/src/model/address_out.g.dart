// GENERATED CODE - DO NOT MODIFY BY HAND

part of 'address_out.dart';

// **************************************************************************
// CopyWithGenerator
// **************************************************************************

abstract class _$AddressOutCWProxy {
  AddressOut city(String city);

  AddressOut fullName(String fullName);

  AddressOut id(String id);

  AddressOut isDefault(bool isDefault);

  AddressOut landmark(String? landmark);

  AddressOut line1(String line1);

  AddressOut line2(String? line2);

  AddressOut phone(String phone);

  AddressOut pincode(String pincode);

  AddressOut stateCode(String stateCode);

  AddressOut stateName(String stateName);

  /// This function **does support** nullification of nullable fields. All `null` values passed to `non-nullable` fields will be ignored. You can also use `AddressOut(...).copyWith.fieldName(...)` to override fields one at a time with nullification support.
  ///
  /// Usage
  /// ```dart
  /// AddressOut(...).copyWith(id: 12, name: "My name")
  /// ````
  AddressOut call({
    String city,
    String fullName,
    String id,
    bool isDefault,
    String? landmark,
    String line1,
    String? line2,
    String phone,
    String pincode,
    String stateCode,
    String stateName,
  });
}

/// Proxy class for `copyWith` functionality. This is a callable class and can be used as follows: `instanceOfAddressOut.copyWith(...)`. Additionally contains functions for specific fields e.g. `instanceOfAddressOut.copyWith.fieldName(...)`
class _$AddressOutCWProxyImpl implements _$AddressOutCWProxy {
  const _$AddressOutCWProxyImpl(this._value);

  final AddressOut _value;

  @override
  AddressOut city(String city) => this(city: city);

  @override
  AddressOut fullName(String fullName) => this(fullName: fullName);

  @override
  AddressOut id(String id) => this(id: id);

  @override
  AddressOut isDefault(bool isDefault) => this(isDefault: isDefault);

  @override
  AddressOut landmark(String? landmark) => this(landmark: landmark);

  @override
  AddressOut line1(String line1) => this(line1: line1);

  @override
  AddressOut line2(String? line2) => this(line2: line2);

  @override
  AddressOut phone(String phone) => this(phone: phone);

  @override
  AddressOut pincode(String pincode) => this(pincode: pincode);

  @override
  AddressOut stateCode(String stateCode) => this(stateCode: stateCode);

  @override
  AddressOut stateName(String stateName) => this(stateName: stateName);

  @override
  /// This function **does support** nullification of nullable fields. All `null` values passed to `non-nullable` fields will be ignored. You can also use `AddressOut(...).copyWith.fieldName(...)` to override fields one at a time with nullification support.
  ///
  /// Usage
  /// ```dart
  /// AddressOut(...).copyWith(id: 12, name: "My name")
  /// ````
  AddressOut call({
    Object? city = const $CopyWithPlaceholder(),
    Object? fullName = const $CopyWithPlaceholder(),
    Object? id = const $CopyWithPlaceholder(),
    Object? isDefault = const $CopyWithPlaceholder(),
    Object? landmark = const $CopyWithPlaceholder(),
    Object? line1 = const $CopyWithPlaceholder(),
    Object? line2 = const $CopyWithPlaceholder(),
    Object? phone = const $CopyWithPlaceholder(),
    Object? pincode = const $CopyWithPlaceholder(),
    Object? stateCode = const $CopyWithPlaceholder(),
    Object? stateName = const $CopyWithPlaceholder(),
  }) {
    return AddressOut(
      city: city == const $CopyWithPlaceholder()
          ? _value.city
          // ignore: cast_nullable_to_non_nullable
          : city as String,
      fullName: fullName == const $CopyWithPlaceholder()
          ? _value.fullName
          // ignore: cast_nullable_to_non_nullable
          : fullName as String,
      id: id == const $CopyWithPlaceholder()
          ? _value.id
          // ignore: cast_nullable_to_non_nullable
          : id as String,
      isDefault: isDefault == const $CopyWithPlaceholder()
          ? _value.isDefault
          // ignore: cast_nullable_to_non_nullable
          : isDefault as bool,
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

extension $AddressOutCopyWith on AddressOut {
  /// Returns a callable class that can be used as follows: `instanceOfAddressOut.copyWith(...)` or like so:`instanceOfAddressOut.copyWith.fieldName(...)`.
  // ignore: library_private_types_in_public_api
  _$AddressOutCWProxy get copyWith => _$AddressOutCWProxyImpl(this);
}

// **************************************************************************
// JsonSerializableGenerator
// **************************************************************************

AddressOut _$AddressOutFromJson(Map<String, dynamic> json) => $checkedCreate(
  'AddressOut',
  json,
  ($checkedConvert) {
    $checkKeys(
      json,
      requiredKeys: const [
        'city',
        'full_name',
        'id',
        'is_default',
        'landmark',
        'line1',
        'line2',
        'phone',
        'pincode',
        'state_code',
        'state_name',
      ],
    );
    final val = AddressOut(
      city: $checkedConvert('city', (v) => v as String),
      fullName: $checkedConvert('full_name', (v) => v as String),
      id: $checkedConvert('id', (v) => v as String),
      isDefault: $checkedConvert('is_default', (v) => v as bool),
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
    'isDefault': 'is_default',
    'stateCode': 'state_code',
    'stateName': 'state_name',
  },
);

Map<String, dynamic> _$AddressOutToJson(AddressOut instance) =>
    <String, dynamic>{
      'city': instance.city,
      'full_name': instance.fullName,
      'id': instance.id,
      'is_default': instance.isDefault,
      'landmark': instance.landmark,
      'line1': instance.line1,
      'line2': instance.line2,
      'phone': instance.phone,
      'pincode': instance.pincode,
      'state_code': instance.stateCode,
      'state_name': instance.stateName,
    };
