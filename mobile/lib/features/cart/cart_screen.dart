import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:go_router/go_router.dart';
import 'package:lucide_icons_flutter/lucide_icons.dart';
import 'package:material_ui/material_ui.dart';
import 'package:storefront_api/storefront_api.dart';

import '../../core/api/api_failure.dart';
import '../../core/money.dart';
import '../../core/theme/app_theme.dart';
import '../../core/theme/tokens.dart';
import '../catalog/widgets.dart';
import 'add_to_cart.dart';
import 'cart_controller.dart';

class CartScreen extends ConsumerWidget {
  const CartScreen({super.key});

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final cart = ref.watch(cartProvider);
    return Scaffold(
      appBar: AppBar(title: const Text('Your cart')),
      body: RefreshIndicator(
        onRefresh: () => ref.refresh(cartProvider.future),
        child: cart.when(
          loading: () => const Center(child: CircularProgressIndicator()),
          error: (e, _) => ListView(children: [Padding(padding: const EdgeInsets.all(24), child: Text(ApiFailure.from(e).message))]),
          data: (c) {
            if (c == null) {
              return _Empty(
                title: 'Sign in to see your cart',
                action: FilledButton(onPressed: () => context.push('/sign-in'), child: const Text('Sign in')),
              );
            }
            if (c.items.isEmpty) {
              return _Empty(
                title: 'Your cart is empty',
                action: FilledButton(onPressed: () => context.go('/'), child: const Text('Browse products')),
              );
            }
            return ListView(
              padding: const EdgeInsets.all(16),
              children: [
                _DeliveryProgress(cart: c),
                const SizedBox(height: 8),
                for (final item in c.items) _CartLine(item: item),
                const SizedBox(height: 16),
                _Summary(cart: c),
                const SizedBox(height: 16),
                FilledButton(
                  onPressed: c.canCheckout
                      ? () => ScaffoldMessenger.of(context).showSnackBar(
                          const SnackBar(
                            content: Text('Checkout in the app arrives in the next step. You can check out on the website today.'),
                            behavior: SnackBarBehavior.floating,
                          ),
                        )
                      : null,
                  child: const Text('Checkout'),
                ),
                if (!c.canCheckout)
                  const Padding(
                    padding: EdgeInsets.only(top: 8),
                    child: Text('Fix or remove the highlighted items to check out.', textAlign: TextAlign.center),
                  ),
              ],
            );
          },
        ),
      ),
    );
  }
}

class _Empty extends StatelessWidget {
  const _Empty({required this.title, required this.action});

  final String title;
  final Widget action;

  @override
  Widget build(BuildContext context) => ListView(
    children: [
      const SizedBox(height: 120),
      const Icon(LucideIcons.shoppingBag, size: 44, color: Palette.inkTertiary),
      const SizedBox(height: 16),
      Text(title, textAlign: TextAlign.center, style: display(24)),
      const SizedBox(height: 24),
      Center(child: action),
    ],
  );
}

class _DeliveryProgress extends StatelessWidget {
  const _DeliveryProgress({required this.cart});

  final CartOut cart;

  @override
  Widget build(BuildContext context) {
    final s = cart.summary;
    final threshold = s.freeDeliveryThreshold.amount;
    final progress = threshold == 0 ? 1.0 : (s.subtotal.amount / threshold).clamp(0.0, 1.0);
    final done = s.amountToFreeDelivery.amount <= 0;
    final tone = done ? Tone.ok : Tone.info;
    return Container(
      padding: const EdgeInsets.all(12),
      decoration: BoxDecoration(
        color: tone.bg,
        border: Border.all(color: tone.border),
        borderRadius: const BorderRadius.all(Radii.xxl),
      ),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Row(
            children: [
              Icon(LucideIcons.truck, size: 16, color: tone.fg),
              const SizedBox(width: 8),
              Expanded(
                child: Text(
                  done
                      ? "You've unlocked FREE delivery"
                      : 'Add ${formatInr(s.amountToFreeDelivery.amount)} more for FREE delivery',
                  style: TextStyle(color: tone.fg, fontWeight: FontWeight.w500),
                ),
              ),
            ],
          ),
          const SizedBox(height: 8),
          ClipRRect(
            borderRadius: BorderRadius.circular(99),
            child: LinearProgressIndicator(
              value: progress,
              minHeight: 6,
              color: Palette.primary,
              backgroundColor: Palette.raised,
              semanticsLabel: 'Progress to free delivery',
            ),
          ),
        ],
      ),
    );
  }
}

class _CartLine extends ConsumerWidget {
  const _CartLine({required this.item});

  final CartItemOut item;

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final controller = ref.read(cartProvider.notifier);
    ref.watch(cartProvider);
    final busy = controller.busyVariant == item.variantId;
    final status = item.status.value;
    final sellable = status != 'unavailable' && item.maxQuantity > 0;

    Future<void> set(int q) async {
      try {
        await controller.setQuantity(item.variantId, q);
      } catch (e) {
        if (context.mounted) showFailure(context, e);
      }
    }

    return Padding(
      padding: const EdgeInsets.symmetric(vertical: 12),
      child: Row(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          SizedBox(
            width: 76,
            child: GestureDetector(
              onTap: () => context.push('/product/${item.productSlug}'),
              child: ProductImage(image: item.image, title: item.productTitle, aspectRatio: 1),
            ),
          ),
          const SizedBox(width: 12),
          Expanded(
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                Row(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    Expanded(child: Text(item.productTitle, style: const TextStyle(fontWeight: FontWeight.w600))),
                    Text(formatInr(item.lineTotal.amount), style: const TextStyle(fontWeight: FontWeight.w700, fontFeatures: tabular)),
                  ],
                ),
                Text(
                  '${item.variantName} · ${formatInr(item.unitPrice.amount)} each',
                  style: const TextStyle(fontSize: 12.5, color: Palette.inkSecondary),
                ),
                if (status == 'insufficient_stock') LowStockPill(item.availableQuantity),
                if (status == 'out_of_stock') Text('Out of stock', style: TextStyle(color: Tone.error.fg, fontWeight: FontWeight.w600)),
                if (status == 'unavailable') const Text('No longer available', style: TextStyle(color: Palette.inkSecondary)),
                if (item.priceChanged)
                  Text(
                    item.unitPrice.amount < item.addedUnitPrice.amount
                        ? 'Price dropped by ${formatInr(item.addedUnitPrice.amount - item.unitPrice.amount)}'
                        : 'Price increased by ${formatInr(item.unitPrice.amount - item.addedUnitPrice.amount)}',
                    style: TextStyle(
                      fontSize: 12.5,
                      color: item.unitPrice.amount < item.addedUnitPrice.amount ? Tone.ok.fg : Tone.warning.fg,
                    ),
                  ),
                const SizedBox(height: 6),
                Row(
                  children: [
                    if (sellable)
                      QuantityStepper(
                        value: item.quantity,
                        max: item.maxQuantity > item.quantity ? item.maxQuantity : item.quantity,
                        enabled: !busy,
                        compact: true,
                        onChanged: set,
                      ),
                    const Spacer(),
                    IconButton(
                      tooltip: 'Remove ${item.productTitle}',
                      onPressed: busy ? null : () => set(0),
                      icon: const Icon(LucideIcons.trash2, size: 18, color: Palette.inkTertiary),
                    ),
                  ],
                ),
              ],
            ),
          ),
        ],
      ),
    );
  }
}

class _Summary extends StatelessWidget {
  const _Summary({required this.cart});

  final CartOut cart;

  @override
  Widget build(BuildContext context) {
    final s = cart.summary;
    Widget row(String label, String value, {bool bold = false, bool small = false}) => Padding(
      padding: const EdgeInsets.symmetric(vertical: 3),
      child: Row(
        children: [
          Expanded(child: Text(label, style: TextStyle(color: small ? Palette.inkTertiary : Palette.inkSecondary, fontSize: small ? 12 : 14))),
          Text(
            value,
            style: TextStyle(
              fontFeatures: tabular,
              fontWeight: bold ? FontWeight.w700 : FontWeight.w400,
              fontSize: bold ? 17 : (small ? 12 : 14),
            ),
          ),
        ],
      ),
    );
    return Container(
      padding: const EdgeInsets.all(16),
      decoration: BoxDecoration(
        color: Palette.surface,
        border: Border.all(color: Palette.line),
        borderRadius: const BorderRadius.all(Radii.xxl),
      ),
      child: Column(
        children: [
          row('Subtotal', formatInr(s.subtotal.amount)),
          row('Delivery', s.deliveryCharge.amount == 0 ? 'FREE' : formatInr(s.deliveryCharge.amount)),
          const Divider(height: 20),
          row('Total', formatInr(s.total.amount), bold: true),
          row('Inclusive of GST', formatInr(s.gstIncluded.amount), small: true),
        ],
      ),
    );
  }
}
