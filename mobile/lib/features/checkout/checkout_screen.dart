import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:go_router/go_router.dart';
import 'package:lucide_icons_flutter/lucide_icons.dart';
import 'package:material_ui/material_ui.dart';
import 'package:storefront_api/storefront_api.dart';

import '../../core/api/api_client.dart';
import '../../core/api/api_failure.dart';
import '../../core/ids.dart';
import '../../core/money.dart';
import '../../core/theme/app_theme.dart';
import '../../core/theme/tokens.dart';
import '../addresses/addresses.dart';
import '../cart/cart_controller.dart';
import '../orders/orders.dart';

/// Address → payment method → place order (SOT §4 "Orders: placement").
class CheckoutScreen extends ConsumerStatefulWidget {
  const CheckoutScreen({super.key});

  @override
  ConsumerState<CheckoutScreen> createState() => _CheckoutScreenState();
}

class _CheckoutScreenState extends ConsumerState<CheckoutScreen> {
  String? _addressId;
  String _method = 'cod';
  bool _busy = false;
  String? _error;
  // One Idempotency-Key per distinct order request; a retry of the same request reuses it.
  (String, String)? _key;

  String _keyFor(String body) {
    if (_key == null || _key!.$1 != body) _key = (body, newIdempotencyKey());
    return _key!.$2;
  }

  Future<void> _place(CartOut cart, String addressId) async {
    setState(() {
      _busy = true;
      _error = null;
    });
    final body = PlaceOrder(
      addressId: addressId,
      paymentMethod: PlaceOrderPaymentMethodEnum.values.firstWhere((m) => m.value == _method),
      expectedTotal: cart.summary.total,
    );
    try {
      final res = await ref.read(apiProvider).getOrdersApi().placeOrderApiV1OrdersPost(
        idempotencyKey: _keyFor('$addressId|$_method|${cart.summary.total.amount}'),
        placeOrder: body,
      );
      _key = null;
      ref.invalidate(cartProvider);
      ref.invalidate(ordersProvider);
      if (mounted) context.pushReplacement('/orders/${res.data!.id}${_method == 'online' ? '?pay=1' : ''}');
    } catch (e) {
      final f = ApiFailure.from(e);
      setState(() {
        _error = switch (f.code) {
          'price_changed' => 'Prices changed since you opened checkout. Please review the new total and try again.',
          'cod_limit_exceeded' =>
            'Cash on Delivery is available up to ${formatInr((f.firstMeta['max_amount'] as int?) ?? 200000)}. Please choose online payment.',
          _ => f.message,
        };
      });
      if (f.code == 'price_changed' || f.code == 'cart_not_ready') ref.invalidate(cartProvider);
    } finally {
      if (mounted) setState(() => _busy = false);
    }
  }

  @override
  Widget build(BuildContext context) {
    final cart = ref.watch(cartProvider);
    final addresses = ref.watch(addressesProvider);
    final list = addresses.value ?? const <AddressOut>[];
    final selected = _addressId ?? (list.where((a) => a.isDefault).firstOrNull ?? list.firstOrNull)?.id;
    final c = cart.value;

    Widget section(String title, Widget child) => Padding(
      padding: const EdgeInsets.only(bottom: 20),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [Text(title, style: display(20)), const SizedBox(height: 10), child],
      ),
    );
    Widget choice({required bool selected, required VoidCallback onTap, required Widget child}) => Padding(
      padding: const EdgeInsets.only(bottom: 8),
      child: Material(
        color: selected ? Tone.ok.bg : Palette.surface,
        shape: RoundedRectangleBorder(
          borderRadius: const BorderRadius.all(Radii.xxl),
          side: BorderSide(color: selected ? Palette.primary : Palette.line, width: selected ? 1.5 : 1),
        ),
        child: InkWell(
          borderRadius: const BorderRadius.all(Radii.xxl),
          onTap: onTap,
          child: Padding(
            padding: const EdgeInsets.all(14),
            child: Row(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                Icon(selected ? LucideIcons.circleCheck : LucideIcons.circle, size: 20, color: Palette.primary),
                const SizedBox(width: 12),
                Expanded(child: child),
              ],
            ),
          ),
        ),
      ),
    );

    return Scaffold(
      appBar: AppBar(title: const Text('Checkout')),
      body: c == null || addresses.isLoading
          ? const Center(child: CircularProgressIndicator())
          : c.items.isEmpty
          ? const Center(child: Text('Your cart is empty.'))
          : ListView(
              padding: const EdgeInsets.all(16),
              children: [
                section(
                  '1. Delivery address',
                  Column(
                    crossAxisAlignment: CrossAxisAlignment.stretch,
                    children: [
                      for (final a in list)
                        choice(selected: a.id == selected, onTap: () => setState(() => _addressId = a.id), child: AddressText(a)),
                      OutlinedButton.icon(
                        onPressed: () async {
                          final created = await context.push<AddressOut>('/addresses/new');
                          if (created != null) setState(() => _addressId = created.id);
                        },
                        icon: const Icon(LucideIcons.plus, size: 18),
                        label: Text(list.isEmpty ? 'Add a delivery address' : 'Add a new address'),
                      ),
                    ],
                  ),
                ),
                section(
                  '2. Payment',
                  Column(
                    children: [
                      choice(
                        selected: _method == 'cod',
                        onTap: () => setState(() => _method = 'cod'),
                        child: const Column(
                          crossAxisAlignment: CrossAxisAlignment.start,
                          children: [
                            Text('Cash on Delivery', style: TextStyle(fontWeight: FontWeight.w600)),
                            Text('Pay when the order arrives (up to ₹2,000).', style: TextStyle(color: Palette.inkSecondary, fontSize: 13)),
                          ],
                        ),
                      ),
                      choice(
                        selected: _method == 'online',
                        onTap: () => setState(() => _method = 'online'),
                        child: const Column(
                          crossAxisAlignment: CrossAxisAlignment.start,
                          children: [
                            Text('Pay online', style: TextStyle(fontWeight: FontWeight.w600)),
                            Text(
                              'UPI, cards, netbanking. In development this opens the simulated gateway (no real money).',
                              style: TextStyle(color: Palette.inkSecondary, fontSize: 13),
                            ),
                          ],
                        ),
                      ),
                    ],
                  ),
                ),
                section(
                  '3. Summary',
                  Container(
                    padding: const EdgeInsets.all(14),
                    decoration: BoxDecoration(color: Palette.surface, border: Border.all(color: Palette.line), borderRadius: const BorderRadius.all(Radii.xxl)),
                    child: Column(
                      children: [
                        for (final i in c.items)
                          Padding(
                            padding: const EdgeInsets.symmetric(vertical: 3),
                            child: Row(
                              children: [
                                Expanded(child: Text('${i.productTitle} · ${i.variantName} × ${i.quantity}', style: const TextStyle(fontSize: 13))),
                                Text(formatInr(i.lineTotal.amount), style: const TextStyle(fontFeatures: tabular)),
                              ],
                            ),
                          ),
                        const Divider(height: 18),
                        _line('Delivery', c.summary.deliveryCharge.amount == 0 ? 'FREE' : formatInr(c.summary.deliveryCharge.amount)),
                        _line('Total', formatInr(c.summary.total.amount), bold: true),
                        _line('Inclusive of GST', formatInr(c.summary.gstIncluded.amount), muted: true),
                      ],
                    ),
                  ),
                ),
                if (!c.canCheckout)
                  Padding(
                    padding: const EdgeInsets.only(bottom: 12),
                    child: Text('Some items need attention in your cart first.', style: TextStyle(color: Tone.warning.fg)),
                  ),
                if (_error != null)
                  Padding(padding: const EdgeInsets.only(bottom: 12), child: Text(_error!, style: TextStyle(color: Tone.error.fg))),
                FilledButton(
                  onPressed: _busy || selected == null || !c.canCheckout ? null : () => _place(c, selected),
                  child: Text(
                    _busy
                        ? 'Placing order…'
                        : _method == 'cod'
                        ? 'Place order · ${formatInr(c.summary.total.amount)}'
                        : 'Pay ${formatInr(c.summary.total.amount)}',
                  ),
                ),
                const SizedBox(height: 8),
                const Text(
                  'CGST + SGST or IGST is worked out from the delivery state.',
                  textAlign: TextAlign.center,
                  style: TextStyle(fontSize: 12, color: Palette.inkTertiary),
                ),
              ],
            ),
    );
  }

  Widget _line(String l, String v, {bool bold = false, bool muted = false}) => Padding(
    padding: const EdgeInsets.symmetric(vertical: 2),
    child: Row(
      children: [
        Expanded(child: Text(l, style: TextStyle(color: muted ? Palette.inkTertiary : Palette.inkSecondary, fontSize: muted ? 12 : 14))),
        Text(v, style: TextStyle(fontFeatures: tabular, fontWeight: bold ? FontWeight.w700 : FontWeight.w400, fontSize: bold ? 17 : 14)),
      ],
    ),
  );
}
