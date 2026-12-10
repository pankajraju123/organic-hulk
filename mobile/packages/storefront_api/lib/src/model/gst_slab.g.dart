// GENERATED CODE - DO NOT MODIFY BY HAND

part of 'gst_slab.dart';

// **************************************************************************
// CopyWithGenerator
// **************************************************************************

abstract class _$GstSlabCWProxy {
  GstSlab rateAboveBps(int rateAboveBps);

  GstSlab threshold(Money threshold);

  /// This function **does support** nullification of nullable fields. All `null` values passed to `non-nullable` fields will be ignored. You can also use `GstSlab(...).copyWith.fieldName(...)` to override fields one at a time with nullification support.
  ///
  /// Usage
  /// ```dart
  /// GstSlab(...).copyWith(id: 12, name: "My name")
  /// ````
  GstSlab call({int rateAboveBps, Money threshold});
}

/// Proxy class for `copyWith` functionality. This is a callable class and can be used as follows: `instanceOfGstSlab.copyWith(...)`. Additionally contains functions for specific fields e.g. `instanceOfGstSlab.copyWith.fieldName(...)`
class _$GstSlabCWProxyImpl implements _$GstSlabCWProxy {
  const _$GstSlabCWProxyImpl(this._value);

  final GstSlab _value;

  @override
  GstSlab rateAboveBps(int rateAboveBps) => this(rateAboveBps: rateAboveBps);

  @override
  GstSlab threshold(Money threshold) => this(threshold: threshold);

  @override
  /// This function **does support** nullification of nullable fields. All `null` values passed to `non-nullable` fields will be ignored. You can also use `GstSlab(...).copyWith.fieldName(...)` to override fields one at a time with nullification support.
  ///
  /// Usage
  /// ```dart
  /// GstSlab(...).copyWith(id: 12, name: "My name")
  /// ````
  GstSlab call({
    Object? rateAboveBps = const $CopyWithPlaceholder(),
    Object? threshold = const $CopyWithPlaceholder(),
  }) {
    return GstSlab(
      rateAboveBps: rateAboveBps == const $CopyWithPlaceholder()
          ? _value.rateAboveBps
          // ignore: cast_nullable_to_non_nullable
          : rateAboveBps as int,
      threshold: threshold == const $CopyWithPlaceholder()
          ? _value.threshold
          // ignore: cast_nullable_to_non_nullable
          : threshold as Money,
    );
  }
}

extension $GstSlabCopyWith on GstSlab {
  /// Returns a callable class that can be used as follows: `instanceOfGstSlab.copyWith(...)` or like so:`instanceOfGstSlab.copyWith.fieldName(...)`.
  // ignore: library_private_types_in_public_api
  _$GstSlabCWProxy get copyWith => _$GstSlabCWProxyImpl(this);
}

// **************************************************************************
// JsonSerializableGenerator
// **************************************************************************

GstSlab _$GstSlabFromJson(Map<String, dynamic> json) =>
    $checkedCreate('GstSlab', json, ($checkedConvert) {
      $checkKeys(json, requiredKeys: const ['rate_above_bps', 'threshold']);
      final val = GstSlab(
        rateAboveBps: $checkedConvert(
          'rate_above_bps',
          (v) => (v as num).toInt(),
        ),
        threshold: $checkedConvert(
          'threshold',
          (v) => Money.fromJson(v as Map<String, dynamic>),
        ),
      );
      return val;
    }, fieldKeyMap: const {'rateAboveBps': 'rate_above_bps'});

Map<String, dynamic> _$GstSlabToJson(GstSlab instance) => <String, dynamic>{
  'rate_above_bps': instance.rateAboveBps,
  'threshold': instance.threshold.toJson(),
};
