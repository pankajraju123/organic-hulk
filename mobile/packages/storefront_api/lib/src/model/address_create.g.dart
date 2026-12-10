// GENERATED CODE - DO NOT MODIFY BY HAND

part of 'address_create.dart';

// **************************************************************************
// CopyWithGenerator
// **************************************************************************

abstract class _$AddressCreateCWProxy {
  AddressCreate city(String city);

  AddressCreate fullName(String fullName);

  AddressCreate isDefault(bool? isDefault);

  AddressCreate landmark(String? landmark);

  AddressCreate line1(String line1);

  AddressCreate line2(String? line2);

  AddressCreate phone(String phone);

  AddressCreate pincode(String pincode);

  AddressCreate stateCode(AddressCreateStateCodeEnum stateCode);

  /// This function **does support** nullification of nullable fields. All `null` values passed to `non-nullable` fields will be ignored. You can also use `AddressCreate(...).copyWith.fieldName(...)` to override fields one at a time with nullification support.
  ///
  /// Usage
  /// ```dart
  /// AddressCreate(...).copyWith(id: 12, name: "My name")
  /// ````
  AddressCreate call({
    String city,
    String fullName,
    bool? isDefault,
    String? landmark,
    String line1,
    String? line2,
    String phone,
    String pincode,
    AddressCreateStateCodeEnum stateCode,
  });
}

/// Proxy class for `copyWith` functionality. This is a callable class and can be used as follows: `instanceOfAddressCreate.copyWith(...)`. Additionally contains functions for specific fields e.g. `instanceOfAddressCreate.copyWith.fieldName(...)`
class _$AddressCreateCWProxyImpl implements _$AddressCreateCWProxy {
  const _$AddressCreateCWProxyImpl(this._value);

  final AddressCreate _value;

  @override
  AddressCreate city(String city) => this(city: city);

  @override
  AddressCreate fullName(String fullName) => this(fullName: fullName);

  @override
  AddressCreate isDefault(bool? isDefault) => this(isDefault: isDefault);

  @override
  AddressCreate landmark(String? landmark) => this(landmark: landmark);

  @override
  AddressCreate line1(String line1) => this(line1: line1);

  @override
  AddressCreate line2(String? line2) => this(line2: line2);

  @override
  AddressCreate phone(String phone) => this(phone: phone);

  @override
  AddressCreate pincode(String pincode) => this(pincode: pincode);

  @override
  AddressCreate stateCode(AddressCreateStateCodeEnum stateCode) =>
      this(stateCode: stateCode);

  @override
  /// This function **does support** nullification of nullable fields. All `null` values passed to `non-nullable` fields will be ignored. You can also use `AddressCreate(...).copyWith.fieldName(...)` to override fields one at a time with nullification support.
  ///
  /// Usage
  /// ```dart
  /// AddressCreate(...).copyWith(id: 12, name: "My name")
  /// ````
  AddressCreate call({
    Object? city = const $CopyWithPlaceholder(),
    Object? fullName = const $CopyWithPlaceholder(),
    Object? isDefault = const $CopyWithPlaceholder(),
    Object? landmark = const $CopyWithPlaceholder(),
    Object? line1 = const $CopyWithPlaceholder(),
    Object? line2 = const $CopyWithPlaceholder(),
    Object? phone = const $CopyWithPlaceholder(),
    Object? pincode = const $CopyWithPlaceholder(),
    Object? stateCode = const $CopyWithPlaceholder(),
  }) {
    return AddressCreate(
      city: city == const $CopyWithPlaceholder()
          ? _value.city
          // ignore: cast_nullable_to_non_nullable
          : city as String,
      fullName: fullName == const $CopyWithPlaceholder()
          ? _value.fullName
          // ignore: cast_nullable_to_non_nullable
          : fullName as String,
      isDefault: isDefault == const $CopyWithPlaceholder()
          ? _value.isDefault
          // ignore: cast_nullable_to_non_nullable
          : isDefault as bool?,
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
          : stateCode as AddressCreateStateCodeEnum,
    );
  }
}

extension $AddressCreateCopyWith on AddressCreate {
  /// Returns a callable class that can be used as follows: `instanceOfAddressCreate.copyWith(...)` or like so:`instanceOfAddressCreate.copyWith.fieldName(...)`.
  // ignore: library_private_types_in_public_api
  _$AddressCreateCWProxy get copyWith => _$AddressCreateCWProxyImpl(this);
}

// **************************************************************************
// JsonSerializableGenerator
// **************************************************************************

AddressCreate _$AddressCreateFromJson(Map<String, dynamic> json) =>
    $checkedCreate(
      'AddressCreate',
      json,
      ($checkedConvert) {
        $checkKeys(
          json,
          requiredKeys: const [
            'city',
            'full_name',
            'line1',
            'phone',
            'pincode',
            'state_code',
          ],
        );
        final val = AddressCreate(
          city: $checkedConvert('city', (v) => v as String),
          fullName: $checkedConvert('full_name', (v) => v as String),
          isDefault: $checkedConvert('is_default', (v) => v as bool? ?? false),
          landmark: $checkedConvert('landmark', (v) => v as String?),
          line1: $checkedConvert('line1', (v) => v as String),
          line2: $checkedConvert('line2', (v) => v as String?),
          phone: $checkedConvert('phone', (v) => v as String),
          pincode: $checkedConvert('pincode', (v) => v as String),
          stateCode: $checkedConvert(
            'state_code',
            (v) => $enumDecode(_$AddressCreateStateCodeEnumEnumMap, v),
          ),
        );
        return val;
      },
      fieldKeyMap: const {
        'fullName': 'full_name',
        'isDefault': 'is_default',
        'stateCode': 'state_code',
      },
    );

Map<String, dynamic> _$AddressCreateToJson(AddressCreate instance) =>
    <String, dynamic>{
      'city': instance.city,
      'full_name': instance.fullName,
      'is_default': ?instance.isDefault,
      'landmark': ?instance.landmark,
      'line1': instance.line1,
      'line2': ?instance.line2,
      'phone': instance.phone,
      'pincode': instance.pincode,
      'state_code': _$AddressCreateStateCodeEnumEnumMap[instance.stateCode]!,
    };

const _$AddressCreateStateCodeEnumEnumMap = {
  AddressCreateStateCodeEnum.n01: '01',
  AddressCreateStateCodeEnum.n02: '02',
  AddressCreateStateCodeEnum.n03: '03',
  AddressCreateStateCodeEnum.n04: '04',
  AddressCreateStateCodeEnum.n05: '05',
  AddressCreateStateCodeEnum.n06: '06',
  AddressCreateStateCodeEnum.n07: '07',
  AddressCreateStateCodeEnum.n08: '08',
  AddressCreateStateCodeEnum.n09: '09',
  AddressCreateStateCodeEnum.n10: '10',
  AddressCreateStateCodeEnum.n11: '11',
  AddressCreateStateCodeEnum.n12: '12',
  AddressCreateStateCodeEnum.n13: '13',
  AddressCreateStateCodeEnum.n14: '14',
  AddressCreateStateCodeEnum.n15: '15',
  AddressCreateStateCodeEnum.n16: '16',
  AddressCreateStateCodeEnum.n17: '17',
  AddressCreateStateCodeEnum.n18: '18',
  AddressCreateStateCodeEnum.n19: '19',
  AddressCreateStateCodeEnum.n20: '20',
  AddressCreateStateCodeEnum.n21: '21',
  AddressCreateStateCodeEnum.n22: '22',
  AddressCreateStateCodeEnum.n23: '23',
  AddressCreateStateCodeEnum.n24: '24',
  AddressCreateStateCodeEnum.n26: '26',
  AddressCreateStateCodeEnum.n27: '27',
  AddressCreateStateCodeEnum.n29: '29',
  AddressCreateStateCodeEnum.n30: '30',
  AddressCreateStateCodeEnum.n31: '31',
  AddressCreateStateCodeEnum.n32: '32',
  AddressCreateStateCodeEnum.n33: '33',
  AddressCreateStateCodeEnum.n34: '34',
  AddressCreateStateCodeEnum.n35: '35',
  AddressCreateStateCodeEnum.n36: '36',
  AddressCreateStateCodeEnum.n37: '37',
  AddressCreateStateCodeEnum.n38: '38',
};
