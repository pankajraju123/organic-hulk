// GENERATED CODE - DO NOT MODIFY BY HAND

part of 'address_update.dart';

// **************************************************************************
// CopyWithGenerator
// **************************************************************************

abstract class _$AddressUpdateCWProxy {
  AddressUpdate city(String? city);

  AddressUpdate fullName(String? fullName);

  AddressUpdate landmark(String? landmark);

  AddressUpdate line1(String? line1);

  AddressUpdate line2(String? line2);

  AddressUpdate phone(String? phone);

  AddressUpdate pincode(String? pincode);

  AddressUpdate stateCode(AddressUpdateStateCodeEnum? stateCode);

  /// This function **does support** nullification of nullable fields. All `null` values passed to `non-nullable` fields will be ignored. You can also use `AddressUpdate(...).copyWith.fieldName(...)` to override fields one at a time with nullification support.
  ///
  /// Usage
  /// ```dart
  /// AddressUpdate(...).copyWith(id: 12, name: "My name")
  /// ````
  AddressUpdate call({
    String? city,
    String? fullName,
    String? landmark,
    String? line1,
    String? line2,
    String? phone,
    String? pincode,
    AddressUpdateStateCodeEnum? stateCode,
  });
}

/// Proxy class for `copyWith` functionality. This is a callable class and can be used as follows: `instanceOfAddressUpdate.copyWith(...)`. Additionally contains functions for specific fields e.g. `instanceOfAddressUpdate.copyWith.fieldName(...)`
class _$AddressUpdateCWProxyImpl implements _$AddressUpdateCWProxy {
  const _$AddressUpdateCWProxyImpl(this._value);

  final AddressUpdate _value;

  @override
  AddressUpdate city(String? city) => this(city: city);

  @override
  AddressUpdate fullName(String? fullName) => this(fullName: fullName);

  @override
  AddressUpdate landmark(String? landmark) => this(landmark: landmark);

  @override
  AddressUpdate line1(String? line1) => this(line1: line1);

  @override
  AddressUpdate line2(String? line2) => this(line2: line2);

  @override
  AddressUpdate phone(String? phone) => this(phone: phone);

  @override
  AddressUpdate pincode(String? pincode) => this(pincode: pincode);

  @override
  AddressUpdate stateCode(AddressUpdateStateCodeEnum? stateCode) =>
      this(stateCode: stateCode);

  @override
  /// This function **does support** nullification of nullable fields. All `null` values passed to `non-nullable` fields will be ignored. You can also use `AddressUpdate(...).copyWith.fieldName(...)` to override fields one at a time with nullification support.
  ///
  /// Usage
  /// ```dart
  /// AddressUpdate(...).copyWith(id: 12, name: "My name")
  /// ````
  AddressUpdate call({
    Object? city = const $CopyWithPlaceholder(),
    Object? fullName = const $CopyWithPlaceholder(),
    Object? landmark = const $CopyWithPlaceholder(),
    Object? line1 = const $CopyWithPlaceholder(),
    Object? line2 = const $CopyWithPlaceholder(),
    Object? phone = const $CopyWithPlaceholder(),
    Object? pincode = const $CopyWithPlaceholder(),
    Object? stateCode = const $CopyWithPlaceholder(),
  }) {
    return AddressUpdate(
      city: city == const $CopyWithPlaceholder()
          ? _value.city
          // ignore: cast_nullable_to_non_nullable
          : city as String?,
      fullName: fullName == const $CopyWithPlaceholder()
          ? _value.fullName
          // ignore: cast_nullable_to_non_nullable
          : fullName as String?,
      landmark: landmark == const $CopyWithPlaceholder()
          ? _value.landmark
          // ignore: cast_nullable_to_non_nullable
          : landmark as String?,
      line1: line1 == const $CopyWithPlaceholder()
          ? _value.line1
          // ignore: cast_nullable_to_non_nullable
          : line1 as String?,
      line2: line2 == const $CopyWithPlaceholder()
          ? _value.line2
          // ignore: cast_nullable_to_non_nullable
          : line2 as String?,
      phone: phone == const $CopyWithPlaceholder()
          ? _value.phone
          // ignore: cast_nullable_to_non_nullable
          : phone as String?,
      pincode: pincode == const $CopyWithPlaceholder()
          ? _value.pincode
          // ignore: cast_nullable_to_non_nullable
          : pincode as String?,
      stateCode: stateCode == const $CopyWithPlaceholder()
          ? _value.stateCode
          // ignore: cast_nullable_to_non_nullable
          : stateCode as AddressUpdateStateCodeEnum?,
    );
  }
}

extension $AddressUpdateCopyWith on AddressUpdate {
  /// Returns a callable class that can be used as follows: `instanceOfAddressUpdate.copyWith(...)` or like so:`instanceOfAddressUpdate.copyWith.fieldName(...)`.
  // ignore: library_private_types_in_public_api
  _$AddressUpdateCWProxy get copyWith => _$AddressUpdateCWProxyImpl(this);
}

// **************************************************************************
// JsonSerializableGenerator
// **************************************************************************

AddressUpdate _$AddressUpdateFromJson(Map<String, dynamic> json) =>
    $checkedCreate(
      'AddressUpdate',
      json,
      ($checkedConvert) {
        final val = AddressUpdate(
          city: $checkedConvert('city', (v) => v as String?),
          fullName: $checkedConvert('full_name', (v) => v as String?),
          landmark: $checkedConvert('landmark', (v) => v as String?),
          line1: $checkedConvert('line1', (v) => v as String?),
          line2: $checkedConvert('line2', (v) => v as String?),
          phone: $checkedConvert('phone', (v) => v as String?),
          pincode: $checkedConvert('pincode', (v) => v as String?),
          stateCode: $checkedConvert(
            'state_code',
            (v) => $enumDecodeNullable(_$AddressUpdateStateCodeEnumEnumMap, v),
          ),
        );
        return val;
      },
      fieldKeyMap: const {'fullName': 'full_name', 'stateCode': 'state_code'},
    );

Map<String, dynamic> _$AddressUpdateToJson(AddressUpdate instance) =>
    <String, dynamic>{
      'city': ?instance.city,
      'full_name': ?instance.fullName,
      'landmark': ?instance.landmark,
      'line1': ?instance.line1,
      'line2': ?instance.line2,
      'phone': ?instance.phone,
      'pincode': ?instance.pincode,
      'state_code': ?_$AddressUpdateStateCodeEnumEnumMap[instance.stateCode],
    };

const _$AddressUpdateStateCodeEnumEnumMap = {
  AddressUpdateStateCodeEnum.n01: '01',
  AddressUpdateStateCodeEnum.n02: '02',
  AddressUpdateStateCodeEnum.n03: '03',
  AddressUpdateStateCodeEnum.n04: '04',
  AddressUpdateStateCodeEnum.n05: '05',
  AddressUpdateStateCodeEnum.n06: '06',
  AddressUpdateStateCodeEnum.n07: '07',
  AddressUpdateStateCodeEnum.n08: '08',
  AddressUpdateStateCodeEnum.n09: '09',
  AddressUpdateStateCodeEnum.n10: '10',
  AddressUpdateStateCodeEnum.n11: '11',
  AddressUpdateStateCodeEnum.n12: '12',
  AddressUpdateStateCodeEnum.n13: '13',
  AddressUpdateStateCodeEnum.n14: '14',
  AddressUpdateStateCodeEnum.n15: '15',
  AddressUpdateStateCodeEnum.n16: '16',
  AddressUpdateStateCodeEnum.n17: '17',
  AddressUpdateStateCodeEnum.n18: '18',
  AddressUpdateStateCodeEnum.n19: '19',
  AddressUpdateStateCodeEnum.n20: '20',
  AddressUpdateStateCodeEnum.n21: '21',
  AddressUpdateStateCodeEnum.n22: '22',
  AddressUpdateStateCodeEnum.n23: '23',
  AddressUpdateStateCodeEnum.n24: '24',
  AddressUpdateStateCodeEnum.n26: '26',
  AddressUpdateStateCodeEnum.n27: '27',
  AddressUpdateStateCodeEnum.n29: '29',
  AddressUpdateStateCodeEnum.n30: '30',
  AddressUpdateStateCodeEnum.n31: '31',
  AddressUpdateStateCodeEnum.n32: '32',
  AddressUpdateStateCodeEnum.n33: '33',
  AddressUpdateStateCodeEnum.n34: '34',
  AddressUpdateStateCodeEnum.n35: '35',
  AddressUpdateStateCodeEnum.n36: '36',
  AddressUpdateStateCodeEnum.n37: '37',
  AddressUpdateStateCodeEnum.n38: '38',
};
