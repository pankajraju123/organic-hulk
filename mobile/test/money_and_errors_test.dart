import 'package:dio/dio.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:storefront/core/api/api_failure.dart';
import 'package:storefront/core/money.dart';

void main() {
  test('formatInr uses Indian grouping and never shows .00', () {
    expect(formatInr(49900), '₹499');
    expect(formatInr(49950), '₹499.50');
    expect(formatInr(12345600), '₹1,23,456');
    expect(formatInr(5), '₹0.05');
    expect(formatInr(-1500), '-₹15');
  });

  test('ApiFailure reads the error envelope', () {
    final request = RequestOptions(path: '/api/v1/cart/items/x');
    final error = DioException(
      requestOptions: request,
      response: Response(
        requestOptions: request,
        statusCode: 409,
        data: {
          'error': {
            'code': 'insufficient_stock',
            'message': 'Only 2 left in stock.',
            'details': [
              {'field': 'quantity', 'issue': 'exceeds_available', 'meta': {'available': 2}},
            ],
            'request_id': 'r1',
          },
        },
      ),
    );
    final failure = ApiFailure.from(error);
    expect(failure.code, 'insufficient_stock');
    expect(failure.message, 'Only 2 left in stock.');
    expect(failure.status, 409);
    expect(failure.firstMeta, {'available': 2});
  });

  test('ApiFailure explains connection errors', () {
    final failure = ApiFailure.from(
      DioException(requestOptions: RequestOptions(), type: DioExceptionType.connectionError),
    );
    expect(failure.code, 'network_error');
    expect(failure.message, contains('adb reverse'));
  });
}
