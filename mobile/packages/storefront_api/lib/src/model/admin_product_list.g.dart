// GENERATED CODE - DO NOT MODIFY BY HAND

part of 'admin_product_list.dart';

// **************************************************************************
// CopyWithGenerator
// **************************************************************************

abstract class _$AdminProductListCWProxy {
  AdminProductList data(List<AdminProductSummary> data);

  AdminProductList nextCursor(String? nextCursor);

  /// This function **does support** nullification of nullable fields. All `null` values passed to `non-nullable` fields will be ignored. You can also use `AdminProductList(...).copyWith.fieldName(...)` to override fields one at a time with nullification support.
  ///
  /// Usage
  /// ```dart
  /// AdminProductList(...).copyWith(id: 12, name: "My name")
  /// ````
  AdminProductList call({List<AdminProductSummary> data, String? nextCursor});
}

/// Proxy class for `copyWith` functionality. This is a callable class and can be used as follows: `instanceOfAdminProductList.copyWith(...)`. Additionally contains functions for specific fields e.g. `instanceOfAdminProductList.copyWith.fieldName(...)`
class _$AdminProductListCWProxyImpl implements _$AdminProductListCWProxy {
  const _$AdminProductListCWProxyImpl(this._value);

  final AdminProductList _value;

  @override
  AdminProductList data(List<AdminProductSummary> data) => this(data: data);

  @override
  AdminProductList nextCursor(String? nextCursor) =>
      this(nextCursor: nextCursor);

  @override
  /// This function **does support** nullification of nullable fields. All `null` values passed to `non-nullable` fields will be ignored. You can also use `AdminProductList(...).copyWith.fieldName(...)` to override fields one at a time with nullification support.
  ///
  /// Usage
  /// ```dart
  /// AdminProductList(...).copyWith(id: 12, name: "My name")
  /// ````
  AdminProductList call({
    Object? data = const $CopyWithPlaceholder(),
    Object? nextCursor = const $CopyWithPlaceholder(),
  }) {
    return AdminProductList(
      data: data == const $CopyWithPlaceholder()
          ? _value.data
          // ignore: cast_nullable_to_non_nullable
          : data as List<AdminProductSummary>,
      nextCursor: nextCursor == const $CopyWithPlaceholder()
          ? _value.nextCursor
          // ignore: cast_nullable_to_non_nullable
          : nextCursor as String?,
    );
  }
}

extension $AdminProductListCopyWith on AdminProductList {
  /// Returns a callable class that can be used as follows: `instanceOfAdminProductList.copyWith(...)` or like so:`instanceOfAdminProductList.copyWith.fieldName(...)`.
  // ignore: library_private_types_in_public_api
  _$AdminProductListCWProxy get copyWith => _$AdminProductListCWProxyImpl(this);
}

// **************************************************************************
// JsonSerializableGenerator
// **************************************************************************

AdminProductList _$AdminProductListFromJson(Map<String, dynamic> json) =>
    $checkedCreate('AdminProductList', json, ($checkedConvert) {
      $checkKeys(json, requiredKeys: const ['data', 'next_cursor']);
      final val = AdminProductList(
        data: $checkedConvert(
          'data',
          (v) => (v as List<dynamic>)
              .map(
                (e) => AdminProductSummary.fromJson(e as Map<String, dynamic>),
              )
              .toList(),
        ),
        nextCursor: $checkedConvert('next_cursor', (v) => v as String?),
      );
      return val;
    }, fieldKeyMap: const {'nextCursor': 'next_cursor'});

Map<String, dynamic> _$AdminProductListToJson(AdminProductList instance) =>
    <String, dynamic>{
      'data': instance.data.map((e) => e.toJson()).toList(),
      'next_cursor': instance.nextCursor,
    };
