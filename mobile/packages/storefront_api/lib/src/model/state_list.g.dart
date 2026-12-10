// GENERATED CODE - DO NOT MODIFY BY HAND

part of 'state_list.dart';

// **************************************************************************
// CopyWithGenerator
// **************************************************************************

abstract class _$StateListCWProxy {
  StateList data(List<StateOut> data);

  /// This function **does support** nullification of nullable fields. All `null` values passed to `non-nullable` fields will be ignored. You can also use `StateList(...).copyWith.fieldName(...)` to override fields one at a time with nullification support.
  ///
  /// Usage
  /// ```dart
  /// StateList(...).copyWith(id: 12, name: "My name")
  /// ````
  StateList call({List<StateOut> data});
}

/// Proxy class for `copyWith` functionality. This is a callable class and can be used as follows: `instanceOfStateList.copyWith(...)`. Additionally contains functions for specific fields e.g. `instanceOfStateList.copyWith.fieldName(...)`
class _$StateListCWProxyImpl implements _$StateListCWProxy {
  const _$StateListCWProxyImpl(this._value);

  final StateList _value;

  @override
  StateList data(List<StateOut> data) => this(data: data);

  @override
  /// This function **does support** nullification of nullable fields. All `null` values passed to `non-nullable` fields will be ignored. You can also use `StateList(...).copyWith.fieldName(...)` to override fields one at a time with nullification support.
  ///
  /// Usage
  /// ```dart
  /// StateList(...).copyWith(id: 12, name: "My name")
  /// ````
  StateList call({Object? data = const $CopyWithPlaceholder()}) {
    return StateList(
      data: data == const $CopyWithPlaceholder()
          ? _value.data
          // ignore: cast_nullable_to_non_nullable
          : data as List<StateOut>,
    );
  }
}

extension $StateListCopyWith on StateList {
  /// Returns a callable class that can be used as follows: `instanceOfStateList.copyWith(...)` or like so:`instanceOfStateList.copyWith.fieldName(...)`.
  // ignore: library_private_types_in_public_api
  _$StateListCWProxy get copyWith => _$StateListCWProxyImpl(this);
}

// **************************************************************************
// JsonSerializableGenerator
// **************************************************************************

StateList _$StateListFromJson(Map<String, dynamic> json) =>
    $checkedCreate('StateList', json, ($checkedConvert) {
      $checkKeys(json, requiredKeys: const ['data']);
      final val = StateList(
        data: $checkedConvert(
          'data',
          (v) => (v as List<dynamic>)
              .map((e) => StateOut.fromJson(e as Map<String, dynamic>))
              .toList(),
        ),
      );
      return val;
    });

Map<String, dynamic> _$StateListToJson(StateList instance) => <String, dynamic>{
  'data': instance.data.map((e) => e.toJson()).toList(),
};
