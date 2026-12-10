// GENERATED CODE - DO NOT MODIFY BY HAND

part of 'admin_order.dart';

// **************************************************************************
// CopyWithGenerator
// **************************************************************************

abstract class _$AdminOrderCWProxy {
  AdminOrder allowedActions(List<AdminOrderAllowedActionsEnum> allowedActions);

  AdminOrder customer(AdminCustomer customer);

  AdminOrder order(OrderOut order);

  /// This function **does support** nullification of nullable fields. All `null` values passed to `non-nullable` fields will be ignored. You can also use `AdminOrder(...).copyWith.fieldName(...)` to override fields one at a time with nullification support.
  ///
  /// Usage
  /// ```dart
  /// AdminOrder(...).copyWith(id: 12, name: "My name")
  /// ````
  AdminOrder call({
    List<AdminOrderAllowedActionsEnum> allowedActions,
    AdminCustomer customer,
    OrderOut order,
  });
}

/// Proxy class for `copyWith` functionality. This is a callable class and can be used as follows: `instanceOfAdminOrder.copyWith(...)`. Additionally contains functions for specific fields e.g. `instanceOfAdminOrder.copyWith.fieldName(...)`
class _$AdminOrderCWProxyImpl implements _$AdminOrderCWProxy {
  const _$AdminOrderCWProxyImpl(this._value);

  final AdminOrder _value;

  @override
  AdminOrder allowedActions(
    List<AdminOrderAllowedActionsEnum> allowedActions,
  ) => this(allowedActions: allowedActions);

  @override
  AdminOrder customer(AdminCustomer customer) => this(customer: customer);

  @override
  AdminOrder order(OrderOut order) => this(order: order);

  @override
  /// This function **does support** nullification of nullable fields. All `null` values passed to `non-nullable` fields will be ignored. You can also use `AdminOrder(...).copyWith.fieldName(...)` to override fields one at a time with nullification support.
  ///
  /// Usage
  /// ```dart
  /// AdminOrder(...).copyWith(id: 12, name: "My name")
  /// ````
  AdminOrder call({
    Object? allowedActions = const $CopyWithPlaceholder(),
    Object? customer = const $CopyWithPlaceholder(),
    Object? order = const $CopyWithPlaceholder(),
  }) {
    return AdminOrder(
      allowedActions: allowedActions == const $CopyWithPlaceholder()
          ? _value.allowedActions
          // ignore: cast_nullable_to_non_nullable
          : allowedActions as List<AdminOrderAllowedActionsEnum>,
      customer: customer == const $CopyWithPlaceholder()
          ? _value.customer
          // ignore: cast_nullable_to_non_nullable
          : customer as AdminCustomer,
      order: order == const $CopyWithPlaceholder()
          ? _value.order
          // ignore: cast_nullable_to_non_nullable
          : order as OrderOut,
    );
  }
}

extension $AdminOrderCopyWith on AdminOrder {
  /// Returns a callable class that can be used as follows: `instanceOfAdminOrder.copyWith(...)` or like so:`instanceOfAdminOrder.copyWith.fieldName(...)`.
  // ignore: library_private_types_in_public_api
  _$AdminOrderCWProxy get copyWith => _$AdminOrderCWProxyImpl(this);
}

// **************************************************************************
// JsonSerializableGenerator
// **************************************************************************

AdminOrder _$AdminOrderFromJson(Map<String, dynamic> json) =>
    $checkedCreate('AdminOrder', json, ($checkedConvert) {
      $checkKeys(
        json,
        requiredKeys: const ['allowed_actions', 'customer', 'order'],
      );
      final val = AdminOrder(
        allowedActions: $checkedConvert(
          'allowed_actions',
          (v) => (v as List<dynamic>)
              .map((e) => $enumDecode(_$AdminOrderAllowedActionsEnumEnumMap, e))
              .toList(),
        ),
        customer: $checkedConvert(
          'customer',
          (v) => AdminCustomer.fromJson(v as Map<String, dynamic>),
        ),
        order: $checkedConvert(
          'order',
          (v) => OrderOut.fromJson(v as Map<String, dynamic>),
        ),
      );
      return val;
    }, fieldKeyMap: const {'allowedActions': 'allowed_actions'});

Map<String, dynamic> _$AdminOrderToJson(AdminOrder instance) =>
    <String, dynamic>{
      'allowed_actions': instance.allowedActions
          .map((e) => _$AdminOrderAllowedActionsEnumEnumMap[e]!)
          .toList(),
      'customer': instance.customer.toJson(),
      'order': instance.order.toJson(),
    };

const _$AdminOrderAllowedActionsEnumEnumMap = {
  AdminOrderAllowedActionsEnum.fulfill: 'fulfill',
  AdminOrderAllowedActionsEnum.cancel: 'cancel',
  AdminOrderAllowedActionsEnum.deliveryFailed: 'delivery_failed',
};
