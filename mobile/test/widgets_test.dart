import 'package:flutter_test/flutter_test.dart';
import 'package:material_ui/material_ui.dart';
import 'package:storefront/features/catalog/widgets.dart';

void main() {
  testWidgets('QuantityStepper respects min and max', (tester) async {
    var value = 1;
    await tester.pumpWidget(
      MaterialApp(
        home: Scaffold(
          body: StatefulBuilder(
            builder: (context, setState) => QuantityStepper(
              value: value,
              max: 2,
              onChanged: (v) => setState(() => value = v),
            ),
          ),
        ),
      ),
    );
    await tester.tap(find.byTooltip('Increase quantity'));
    await tester.pump();
    expect(value, 2);
    await tester.tap(find.byTooltip('Increase quantity')); // at max: disabled
    await tester.pump();
    expect(value, 2);
    await tester.tap(find.byTooltip('Decrease quantity'));
    await tester.pump();
    expect(value, 1);
  });

  testWidgets('badges and low-stock pill show text, not colour alone', (tester) async {
    await tester.pumpWidget(
      const MaterialApp(home: Scaffold(body: Column(children: [ProductBadge('bulk_save'), LowStockPill(3)]))),
    );
    expect(find.text('Bulk save'), findsOneWidget);
    expect(find.text('Only 3 left'), findsOneWidget);
  });
}
