// GENERATED CODE - DO NOT MODIFY BY HAND

part of 'admin_customer.dart';

// **************************************************************************
// CopyWithGenerator
// **************************************************************************

abstract class _$AdminCustomerCWProxy {
  AdminCustomer email(String? email);

  AdminCustomer id(String id);

  /// This function **does support** nullification of nullable fields. All `null` values passed to `non-nullable` fields will be ignored. You can also use `AdminCustomer(...).copyWith.fieldName(...)` to override fields one at a time with nullification support.
  ///
  /// Usage
  /// ```dart
  /// AdminCustomer(...).copyWith(id: 12, name: "My name")
  /// ````
  AdminCustomer call({String? email, String id});
}

/// Proxy class for `copyWith` functionality. This is a callable class and can be used as follows: `instanceOfAdminCustomer.copyWith(...)`. Additionally contains functions for specific fields e.g. `instanceOfAdminCustomer.copyWith.fieldName(...)`
class _$AdminCustomerCWProxyImpl implements _$AdminCustomerCWProxy {
  const _$AdminCustomerCWProxyImpl(this._value);

  final AdminCustomer _value;

  @override
  AdminCustomer email(String? email) => this(email: email);

  @override
  AdminCustomer id(String id) => this(id: id);

  @override
  /// This function **does support** nullification of nullable fields. All `null` values passed to `non-nullable` fields will be ignored. You can also use `AdminCustomer(...).copyWith.fieldName(...)` to override fields one at a time with nullification support.
  ///
  /// Usage
  /// ```dart
  /// AdminCustomer(...).copyWith(id: 12, name: "My name")
  /// ````
  AdminCustomer call({
    Object? email = const $CopyWithPlaceholder(),
    Object? id = const $CopyWithPlaceholder(),
  }) {
    return AdminCustomer(
      email: email == const $CopyWithPlaceholder()
          ? _value.email
          // ignore: cast_nullable_to_non_nullable
          : email as String?,
      id: id == const $CopyWithPlaceholder()
          ? _value.id
          // ignore: cast_nullable_to_non_nullable
          : id as String,
    );
  }
}

extension $AdminCustomerCopyWith on AdminCustomer {
  /// Returns a callable class that can be used as follows: `instanceOfAdminCustomer.copyWith(...)` or like so:`instanceOfAdminCustomer.copyWith.fieldName(...)`.
  // ignore: library_private_types_in_public_api
  _$AdminCustomerCWProxy get copyWith => _$AdminCustomerCWProxyImpl(this);
}

// **************************************************************************
// JsonSerializableGenerator
// **************************************************************************

AdminCustomer _$AdminCustomerFromJson(Map<String, dynamic> json) =>
    $checkedCreate('AdminCustomer', json, ($checkedConvert) {
      $checkKeys(json, requiredKeys: const ['email', 'id']);
      final val = AdminCustomer(
        email: $checkedConvert('email', (v) => v as String?),
        id: $checkedConvert('id', (v) => v as String),
      );
      return val;
    });

Map<String, dynamic> _$AdminCustomerToJson(AdminCustomer instance) =>
    <String, dynamic>{'email': instance.email, 'id': instance.id};
