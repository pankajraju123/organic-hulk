// GENERATED CODE - DO NOT MODIFY BY HAND

part of 'health_checks.dart';

// **************************************************************************
// CopyWithGenerator
// **************************************************************************

abstract class _$HealthChecksCWProxy {
  HealthChecks postgres(HealthChecksPostgresEnum postgres);

  HealthChecks redis(HealthChecksRedisEnum redis);

  /// This function **does support** nullification of nullable fields. All `null` values passed to `non-nullable` fields will be ignored. You can also use `HealthChecks(...).copyWith.fieldName(...)` to override fields one at a time with nullification support.
  ///
  /// Usage
  /// ```dart
  /// HealthChecks(...).copyWith(id: 12, name: "My name")
  /// ````
  HealthChecks call({
    HealthChecksPostgresEnum postgres,
    HealthChecksRedisEnum redis,
  });
}

/// Proxy class for `copyWith` functionality. This is a callable class and can be used as follows: `instanceOfHealthChecks.copyWith(...)`. Additionally contains functions for specific fields e.g. `instanceOfHealthChecks.copyWith.fieldName(...)`
class _$HealthChecksCWProxyImpl implements _$HealthChecksCWProxy {
  const _$HealthChecksCWProxyImpl(this._value);

  final HealthChecks _value;

  @override
  HealthChecks postgres(HealthChecksPostgresEnum postgres) =>
      this(postgres: postgres);

  @override
  HealthChecks redis(HealthChecksRedisEnum redis) => this(redis: redis);

  @override
  /// This function **does support** nullification of nullable fields. All `null` values passed to `non-nullable` fields will be ignored. You can also use `HealthChecks(...).copyWith.fieldName(...)` to override fields one at a time with nullification support.
  ///
  /// Usage
  /// ```dart
  /// HealthChecks(...).copyWith(id: 12, name: "My name")
  /// ````
  HealthChecks call({
    Object? postgres = const $CopyWithPlaceholder(),
    Object? redis = const $CopyWithPlaceholder(),
  }) {
    return HealthChecks(
      postgres: postgres == const $CopyWithPlaceholder()
          ? _value.postgres
          // ignore: cast_nullable_to_non_nullable
          : postgres as HealthChecksPostgresEnum,
      redis: redis == const $CopyWithPlaceholder()
          ? _value.redis
          // ignore: cast_nullable_to_non_nullable
          : redis as HealthChecksRedisEnum,
    );
  }
}

extension $HealthChecksCopyWith on HealthChecks {
  /// Returns a callable class that can be used as follows: `instanceOfHealthChecks.copyWith(...)` or like so:`instanceOfHealthChecks.copyWith.fieldName(...)`.
  // ignore: library_private_types_in_public_api
  _$HealthChecksCWProxy get copyWith => _$HealthChecksCWProxyImpl(this);
}

// **************************************************************************
// JsonSerializableGenerator
// **************************************************************************

HealthChecks _$HealthChecksFromJson(Map<String, dynamic> json) =>
    $checkedCreate('HealthChecks', json, ($checkedConvert) {
      $checkKeys(json, requiredKeys: const ['postgres', 'redis']);
      final val = HealthChecks(
        postgres: $checkedConvert(
          'postgres',
          (v) => $enumDecode(_$HealthChecksPostgresEnumEnumMap, v),
        ),
        redis: $checkedConvert(
          'redis',
          (v) => $enumDecode(_$HealthChecksRedisEnumEnumMap, v),
        ),
      );
      return val;
    });

Map<String, dynamic> _$HealthChecksToJson(HealthChecks instance) =>
    <String, dynamic>{
      'postgres': _$HealthChecksPostgresEnumEnumMap[instance.postgres]!,
      'redis': _$HealthChecksRedisEnumEnumMap[instance.redis]!,
    };

const _$HealthChecksPostgresEnumEnumMap = {HealthChecksPostgresEnum.ok: 'ok'};

const _$HealthChecksRedisEnumEnumMap = {HealthChecksRedisEnum.ok: 'ok'};
