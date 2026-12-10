// GENERATED CODE - DO NOT MODIFY BY HAND

part of 'address_list.dart';

// **************************************************************************
// CopyWithGenerator
// **************************************************************************

abstract class _$AddressListCWProxy {
  AddressList data(List<AddressOut> data);

  /// This function **does support** nullification of nullable fields. All `null` values passed to `non-nullable` fields will be ignored. You can also use `AddressList(...).copyWith.fieldName(...)` to override fields one at a time with nullification support.
  ///
  /// Usage
  /// ```dart
  /// AddressList(...).copyWith(id: 12, name: "My name")
  /// ````
  AddressList call({List<AddressOut> data});
}

/// Proxy class for `copyWith` functionality. This is a callable class and can be used as follows: `instanceOfAddressList.copyWith(...)`. Additionally contains functions for specific fields e.g. `instanceOfAddressList.copyWith.fieldName(...)`
class _$AddressListCWProxyImpl implements _$AddressListCWProxy {
  const _$AddressListCWProxyImpl(this._value);

  final AddressList _value;

  @override
  AddressList data(List<AddressOut> data) => this(data: data);

  @override
  /// This function **does support** nullification of nullable fields. All `null` values passed to `non-nullable` fields will be ignored. You can also use `AddressList(...).copyWith.fieldName(...)` to override fields one at a time with nullification support.
  ///
  /// Usage
  /// ```dart
  /// AddressList(...).copyWith(id: 12, name: "My name")
  /// ````
  AddressList call({Object? data = const $CopyWithPlaceholder()}) {
    return AddressList(
      data: data == const $CopyWithPlaceholder()
          ? _value.data
          // ignore: cast_nullable_to_non_nullable
          : data as List<AddressOut>,
    );
  }
}

extension $AddressListCopyWith on AddressList {
  /// Returns a callable class that can be used as follows: `instanceOfAddressList.copyWith(...)` or like so:`instanceOfAddressList.copyWith.fieldName(...)`.
  // ignore: library_private_types_in_public_api
  _$AddressListCWProxy get copyWith => _$AddressListCWProxyImpl(this);
}

// **************************************************************************
// JsonSerializableGenerator
// **************************************************************************

AddressList _$AddressListFromJson(Map<String, dynamic> json) =>
    $checkedCreate('AddressList', json, ($checkedConvert) {
      $checkKeys(json, requiredKeys: const ['data']);
      final val = AddressList(
        data: $checkedConvert(
          'data',
          (v) => (v as List<dynamic>)
              .map((e) => AddressOut.fromJson(e as Map<String, dynamic>))
              .toList(),
        ),
      );
      return val;
    });

Map<String, dynamic> _$AddressListToJson(AddressList instance) =>
    <String, dynamic>{'data': instance.data.map((e) => e.toJson()).toList()};
