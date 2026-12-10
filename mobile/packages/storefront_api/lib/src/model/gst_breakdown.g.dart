// GENERATED CODE - DO NOT MODIFY BY HAND

part of 'gst_breakdown.dart';

// **************************************************************************
// CopyWithGenerator
// **************************************************************************

abstract class _$GstBreakdownCWProxy {
  GstBreakdown cgst(Money cgst);

  GstBreakdown igst(Money igst);

  GstBreakdown sgst(Money sgst);

  GstBreakdown total(Money total);

  /// This function **does support** nullification of nullable fields. All `null` values passed to `non-nullable` fields will be ignored. You can also use `GstBreakdown(...).copyWith.fieldName(...)` to override fields one at a time with nullification support.
  ///
  /// Usage
  /// ```dart
  /// GstBreakdown(...).copyWith(id: 12, name: "My name")
  /// ````
  GstBreakdown call({Money cgst, Money igst, Money sgst, Money total});
}

/// Proxy class for `copyWith` functionality. This is a callable class and can be used as follows: `instanceOfGstBreakdown.copyWith(...)`. Additionally contains functions for specific fields e.g. `instanceOfGstBreakdown.copyWith.fieldName(...)`
class _$GstBreakdownCWProxyImpl implements _$GstBreakdownCWProxy {
  const _$GstBreakdownCWProxyImpl(this._value);

  final GstBreakdown _value;

  @override
  GstBreakdown cgst(Money cgst) => this(cgst: cgst);

  @override
  GstBreakdown igst(Money igst) => this(igst: igst);

  @override
  GstBreakdown sgst(Money sgst) => this(sgst: sgst);

  @override
  GstBreakdown total(Money total) => this(total: total);

  @override
  /// This function **does support** nullification of nullable fields. All `null` values passed to `non-nullable` fields will be ignored. You can also use `GstBreakdown(...).copyWith.fieldName(...)` to override fields one at a time with nullification support.
  ///
  /// Usage
  /// ```dart
  /// GstBreakdown(...).copyWith(id: 12, name: "My name")
  /// ````
  GstBreakdown call({
    Object? cgst = const $CopyWithPlaceholder(),
    Object? igst = const $CopyWithPlaceholder(),
    Object? sgst = const $CopyWithPlaceholder(),
    Object? total = const $CopyWithPlaceholder(),
  }) {
    return GstBreakdown(
      cgst: cgst == const $CopyWithPlaceholder()
          ? _value.cgst
          // ignore: cast_nullable_to_non_nullable
          : cgst as Money,
      igst: igst == const $CopyWithPlaceholder()
          ? _value.igst
          // ignore: cast_nullable_to_non_nullable
          : igst as Money,
      sgst: sgst == const $CopyWithPlaceholder()
          ? _value.sgst
          // ignore: cast_nullable_to_non_nullable
          : sgst as Money,
      total: total == const $CopyWithPlaceholder()
          ? _value.total
          // ignore: cast_nullable_to_non_nullable
          : total as Money,
    );
  }
}

extension $GstBreakdownCopyWith on GstBreakdown {
  /// Returns a callable class that can be used as follows: `instanceOfGstBreakdown.copyWith(...)` or like so:`instanceOfGstBreakdown.copyWith.fieldName(...)`.
  // ignore: library_private_types_in_public_api
  _$GstBreakdownCWProxy get copyWith => _$GstBreakdownCWProxyImpl(this);
}

// **************************************************************************
// JsonSerializableGenerator
// **************************************************************************

GstBreakdown _$GstBreakdownFromJson(Map<String, dynamic> json) =>
    $checkedCreate('GstBreakdown', json, ($checkedConvert) {
      $checkKeys(json, requiredKeys: const ['cgst', 'igst', 'sgst', 'total']);
      final val = GstBreakdown(
        cgst: $checkedConvert(
          'cgst',
          (v) => Money.fromJson(v as Map<String, dynamic>),
        ),
        igst: $checkedConvert(
          'igst',
          (v) => Money.fromJson(v as Map<String, dynamic>),
        ),
        sgst: $checkedConvert(
          'sgst',
          (v) => Money.fromJson(v as Map<String, dynamic>),
        ),
        total: $checkedConvert(
          'total',
          (v) => Money.fromJson(v as Map<String, dynamic>),
        ),
      );
      return val;
    });

Map<String, dynamic> _$GstBreakdownToJson(GstBreakdown instance) =>
    <String, dynamic>{
      'cgst': instance.cgst.toJson(),
      'igst': instance.igst.toJson(),
      'sgst': instance.sgst.toJson(),
      'total': instance.total.toJson(),
    };
