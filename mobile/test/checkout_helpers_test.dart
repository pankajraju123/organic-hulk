import 'package:flutter_test/flutter_test.dart';
import 'package:storefront/core/ids.dart';
import 'package:storefront/core/theme/tokens.dart';
import 'package:storefront/features/orders/orders.dart';

void main() {
  test('idempotency keys are UUID v4 and unique', () {
    final keys = {for (var i = 0; i < 200; i++) newIdempotencyKey()};
    expect(keys.length, 200);
    for (final k in keys) {
      // The API accepts 8–255 of [A-Za-z0-9._:-]; a v4 UUID fits.
      expect(k, matches(RegExp(r'^[0-9a-f]{8}-[0-9a-f]{4}-4[0-9a-f]{3}-[89ab][0-9a-f]{3}-[0-9a-f]{12}$')));
    }
  });

  test('order states follow the design system mapping', () {
    expect(orderState('pending_payment'), (Tone.warning, 'Awaiting payment'));
    expect(orderState('confirmed'), (Tone.info, 'Order placed'));
    expect(orderState('paid'), (Tone.info, 'Order placed'));
    expect(orderState('fulfilled'), (Tone.ok, 'Delivered'));
    expect(orderState('cancelled'), (Tone.neutral, 'Cancelled'));
  });
}
