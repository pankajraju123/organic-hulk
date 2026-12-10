// GENERATED CODE - DO NOT MODIFY BY HAND

part of 'state_out.dart';

// **************************************************************************
// CopyWithGenerator
// **************************************************************************

abstract class _$StateOutCWProxy {
  StateOut code(String code);

  StateOut name(String name);

  /// This function **does support** nullification of nullable fields. All `null` values passed to `non-nullable` fields will be ignored. You can also use `StateOut(...).copyWith.fieldName(...)` to override fields one at a time with nullification support.
  ///
  /// Usage
  /// ```dart
  /// StateOut(...).copyWith(id: 12, name: "My name")
  /// ````
  StateOut call({String code, String name});
}

/// Proxy class for `copyWith` functionality. This is a callable class and can be used as follows: `instanceOfStateOut.copyWith(...)`. Additionally contains functions for specific fields e.g. `instanceOfStateOut.copyWith.fieldName(...)`
class _$StateOutCWProxyImpl implements _$StateOutCWProxy {
  const _$StateOutCWProxyImpl(this._value);

  final StateOut _value;

  @override
  StateOut code(String code) => this(code: code);

  @override
  StateOut name(String name) => this(name: name);

  @override
  /// This function **does support** nullification of nullable fields. All `null` values passed to `non-nullable` fields will be ignored. You can also use `StateOut(...).copyWith.fieldName(...)` to override fields one at a time with nullification support.
  ///
  /// Usage
  /// ```dart
  /// StateOut(...).copyWith(id: 12, name: "My name")
  /// ````
  StateOut call({
    Object? code = const $CopyWithPlaceholder(),
    Object? name = const $CopyWithPlaceholder(),
  }) {
    return StateOut(
      code: code == const $CopyWithPlaceholder()
          ? _value.code
          // ignore: cast_nullable_to_non_nullable
          : code as String,
      name: name == const $CopyWithPlaceholder()
          ? _value.name
          // ignore: cast_nullable_to_non_nullable
          : name as String,
    );
  }
}

extension $StateOutCopyWith on StateOut {
  /// Returns a callable class that can be used as follows: `instanceOfStateOut.copyWith(...)` or like so:`instanceOfStateOut.copyWith.fieldName(...)`.
  // ignore: library_private_types_in_public_api
  _$StateOutCWProxy get copyWith => _$StateOutCWProxyImpl(this);
}

// **************************************************************************
// JsonSerializableGenerator
// **************************************************************************

StateOut _$StateOutFromJson(Map<String, dynamic> json) =>
    $checkedCreate('StateOut', json, ($checkedConvert) {
      $checkKeys(json, requiredKeys: const ['code', 'name']);
      final val = StateOut(
        code: $checkedConvert('code', (v) => v as String),
        name: $checkedConvert('name', (v) => v as String),
      );
      return val;
    });

Map<String, dynamic> _$StateOutToJson(StateOut instance) => <String, dynamic>{
  'code': instance.code,
  'name': instance.name,
};
