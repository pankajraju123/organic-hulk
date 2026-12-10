import 'package:dio/dio.dart';

/// The API's error envelope `{"error": {code, message, details, request_id}}` (SOT §4).
class ApiFailure implements Exception {
  ApiFailure(this.code, this.message, {this.status, this.details = const []});

  final String code;
  final String message;
  final int? status;
  final List<dynamic> details;

  /// `meta` of the first detail, e.g. `{"available": 2}` for insufficient_stock.
  Map<String, dynamic> get firstMeta {
    final first = details.isEmpty ? null : details.first;
    final meta = first is Map ? first['meta'] : null;
    return meta is Map<String, dynamic> ? meta : const {};
  }

  static ApiFailure from(Object error) {
    if (error is ApiFailure) return error;
    if (error is DioException) {
      final data = error.response?.data;
      final body = data is Map ? data['error'] : null;
      if (body is Map) {
        return ApiFailure(
          '${body['code']}',
          '${body['message']}',
          status: error.response?.statusCode,
          details: body['details'] is List ? body['details'] as List : const [],
        );
      }
      if (error.type == DioExceptionType.connectionError ||
          error.type == DioExceptionType.connectionTimeout) {
        return ApiFailure(
          'network_error',
          "Can't reach the server. Is the API running and `adb reverse tcp:8000 tcp:8000` set?",
        );
      }
    }
    return ApiFailure('unexpected', 'Something went wrong. Please try again.');
  }

  @override
  String toString() => 'ApiFailure($code, $message)';
}
