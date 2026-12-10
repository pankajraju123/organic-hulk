// GENERATED CODE - DO NOT MODIFY BY HAND

part of 'admin_order_action_in.dart';

// **************************************************************************
// CopyWithGenerator
// **************************************************************************

abstract class _$AdminOrderActionInCWProxy {
  AdminOrderActionIn action(AdminOrderActionInActionEnum action);

  /// This function **does support** nullification of nullable fields. All `null` values passed to `non-nullable` fields will be ignored. You can also use `AdminOrderActionIn(...).copyWith.fieldName(...)` to override fields one at a time with nullification support.
  ///
  /// Usage
  /// ```dart
  /// AdminOrderActionIn(...).copyWith(id: 12, name: "My name")
  /// ````
  AdminOrderActionIn call({AdminOrderActionInActionEnum action});
}

/// Proxy class for `copyWith` functionality. This is a callable class and can be used as follows: `instanceOfAdminOrderActionIn.copyWith(...)`. Additionally contains functions for specific fields e.g. `instanceOfAdminOrderActionIn.copyWith.fieldName(...)`
class _$AdminOrderActionInCWProxyImpl implements _$AdminOrderActionInCWProxy {
  const _$AdminOrderActionInCWProxyImpl(this._value);

  final AdminOrderActionIn _value;

  @override
  AdminOrderActionIn action(AdminOrderActionInActionEnum action) =>
      this(action: action);

  @override
  /// This function **does support** nullification of nullable fields. All `null` values passed to `non-nullable` fields will be ignored. You can also use `AdminOrderActionIn(...).copyWith.fieldName(...)` to override fields one at a time with nullification support.
  ///
  /// Usage
  /// ```dart
  /// AdminOrderActionIn(...).copyWith(id: 12, name: "My name")
  /// ````
  AdminOrderActionIn call({Object? action = const $CopyWithPlaceholder()}) {
    return AdminOrderActionIn(
      action: action == const $CopyWithPlaceholder()
          ? _value.action
          // ignore: cast_nullable_to_non_nullable
          : action as AdminOrderActionInActionEnum,
    );
  }
}

extension $AdminOrderActionInCopyWith on AdminOrderActionIn {
  /// Returns a callable class that can be used as follows: `instanceOfAdminOrderActionIn.copyWith(...)` or like so:`instanceOfAdminOrderActionIn.copyWith.fieldName(...)`.
  // ignore: library_private_types_in_public_api
  _$AdminOrderActionInCWProxy get copyWith =>
      _$AdminOrderActionInCWProxyImpl(this);
}

// **************************************************************************
// JsonSerializableGenerator
// **************************************************************************

AdminOrderActionIn _$AdminOrderActionInFromJson(Map<String, dynamic> json) =>
    $checkedCreate('AdminOrderActionIn', json, ($checkedConvert) {
      $checkKeys(json, requiredKeys: const ['action']);
      final val = AdminOrderActionIn(
        action: $checkedConvert(
          'action',
          (v) => $enumDecode(_$AdminOrderActionInActionEnumEnumMap, v),
        ),
      );
      return val;
    });

Map<String, dynamic> _$AdminOrderActionInToJson(AdminOrderActionIn instance) =>
    <String, dynamic>{
      'action': _$AdminOrderActionInActionEnumEnumMap[instance.action]!,
    };

const _$AdminOrderActionInActionEnumEnumMap = {
  AdminOrderActionInActionEnum.fulfill: 'fulfill',
  AdminOrderActionInActionEnum.cancel: 'cancel',
  AdminOrderActionInActionEnum.deliveryFailed: 'delivery_failed',
};
