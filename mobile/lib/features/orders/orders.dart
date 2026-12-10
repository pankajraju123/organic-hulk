import 'dart:async';

import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:go_router/go_router.dart';
import 'package:intl/intl.dart';
import 'package:lucide_icons_flutter/lucide_icons.dart';
import 'package:material_ui/material_ui.dart';
import 'package:storefront_api/storefront_api.dart';
import 'package:url_launcher/url_launcher.dart';

import '../../core/api/api_client.dart';
import '../../core/api/api_failure.dart';
import '../../core/auth/auth_controller.dart';
import '../../core/ids.dart';
import '../../core/money.dart';
import '../../core/theme/app_theme.dart';
import '../../core/theme/tokens.dart';
import '../cart/add_to_cart.dart';

final ordersProvider = FutureProvider<List<OrderSummaryOut>>((ref) async {
  if (await ref.watch(authProvider.future) == null) return const [];
  try {
    return (await ref.watch(apiProvider).getOrdersApi().listOrdersApiV1OrdersGet(limit: 50)).data!.data;
  } catch (e) {
    throw ApiFailure.from(e);
  }
});

final orderProvider = FutureProvider.autoDispose.family<OrderOut, String>((ref, id) async {
  try {
    return (await ref.watch(apiProvider).getOrdersApi().getOrderApiV1OrdersOrderIdGet(orderId: id)).data!;
  } catch (e) {
    throw ApiFailure.from(e);
  }
});

String formatWhen(DateTime t) => DateFormat('d MMM y, h:mm a').format(t.toLocal());

/// Order status → design-system state + label (design-system §1.3).
(Tone, String) orderState(String status) => switch (status) {
  'pending_payment' => (Tone.warning, 'Awaiting payment'),
  'confirmed' || 'paid' => (Tone.info, 'Order placed'),
  'fulfilled' => (Tone.ok, 'Delivered'),
  'cancelled' => (Tone.neutral, 'Cancelled'),
  _ => (Tone.info, 'Refunded'),
};

class StatusPill extends StatelessWidget {
  const StatusPill(this.tone, this.label, {super.key});

  final Tone tone;
  final String label;

  @override
  Widget build(BuildContext context) => Container(
    padding: const EdgeInsets.symmetric(horizontal: 10, vertical: 4),
    decoration: ShapeDecoration(color: tone.bg, shape: StadiumBorder(side: BorderSide(color: tone.border))),
    child: Text(label, style: TextStyle(color: tone.fg, fontSize: 12, fontWeight: FontWeight.w600)),
  );
}

// ── Order history ────────────────────────────────────────────────────────────

class OrdersScreen extends ConsumerWidget {
  const OrdersScreen({super.key});

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final user = ref.watch(authProvider).value;
    final orders = ref.watch(ordersProvider);
    return Scaffold(
      appBar: AppBar(title: const Text('Orders')),
      body: user == null
          ? Center(
              child: FilledButton(onPressed: () => context.push('/sign-in'), child: const Text('Sign in to see orders')),
            )
          : RefreshIndicator(
              onRefresh: () => ref.refresh(ordersProvider.future),
              child: orders.when(
                loading: () => const Center(child: CircularProgressIndicator()),
                error: (e, _) => ListView(children: [Padding(padding: const EdgeInsets.all(24), child: Text(ApiFailure.from(e).message))]),
                data: (list) => list.isEmpty
                    ? ListView(
                        children: [
                          const SizedBox(height: 120),
                          const Icon(LucideIcons.package, size: 44, color: Palette.inkTertiary),
                          const SizedBox(height: 16),
                          Text('No orders yet', textAlign: TextAlign.center, style: display(24)),
                        ],
                      )
                    : ListView.separated(
                        padding: const EdgeInsets.all(16),
                        itemCount: list.length,
                        separatorBuilder: (_, _) => const SizedBox(height: 10),
                        itemBuilder: (_, i) {
                          final o = list[i];
                          final (tone, label) = orderState(o.status.value);
                          return Material(
                            color: Palette.surface,
                            shape: const RoundedRectangleBorder(
                              borderRadius: BorderRadius.all(Radii.xxl),
                              side: BorderSide(color: Palette.line),
                            ),
                            clipBehavior: Clip.antiAlias,
                            child: InkWell(
                              onTap: () => context.push('/orders/${o.id}'),
                              child: Padding(
                                padding: const EdgeInsets.all(14),
                                child: Row(
                                  children: [
                                    Expanded(
                                      child: Column(
                                        crossAxisAlignment: CrossAxisAlignment.start,
                                        children: [
                                          Text(o.number, style: const TextStyle(fontWeight: FontWeight.w600)),
                                          Text(
                                            o.itemCount > 1 ? '${o.firstItemTitle} + ${o.itemCount - 1} more' : o.firstItemTitle,
                                            maxLines: 1,
                                            overflow: TextOverflow.ellipsis,
                                            style: const TextStyle(color: Palette.inkSecondary, fontSize: 13),
                                          ),
                                          Text(formatWhen(o.createdAt), style: const TextStyle(color: Palette.inkTertiary, fontSize: 12)),
                                          const SizedBox(height: 6),
                                          StatusPill(tone, label),
                                        ],
                                      ),
                                    ),
                                    Text(formatInr(o.total.amount), style: const TextStyle(fontWeight: FontWeight.w700, fontFeatures: tabular)),
                                  ],
                                ),
                              ),
                            ),
                          );
                        },
                      ),
              ),
            ),
    );
  }
}

// ── Order detail ─────────────────────────────────────────────────────────────

const _cancelReasons = {
  'customer': 'You cancelled this order.',
  'payment_failed': 'The payment failed or was cancelled, so the order was cancelled.',
  'payment_expired': 'The order was not paid in time, so it was cancelled.',
  'seller': 'The store cancelled this order.',
  'delivery_failed': 'The parcel could not be delivered and came back to the store.',
};

class OrderScreen extends ConsumerStatefulWidget {
  const OrderScreen({super.key, required this.id, this.payNow = false});

  final String id;

  /// Open the payment page right away (just placed an online order).
  final bool payNow;

  @override
  ConsumerState<OrderScreen> createState() => _OrderScreenState();
}

class _OrderScreenState extends ConsumerState<OrderScreen> {
  Timer? _poll;
  late final AppLifecycleListener _lifecycle;
  bool _busy = false;

  @override
  void initState() {
    super.initState();
    // Coming back from the payment page: refresh right away.
    _lifecycle = AppLifecycleListener(onResume: () => ref.invalidate(orderProvider(widget.id)));
    if (widget.payNow) WidgetsBinding.instance.addPostFrameCallback((_) => _pay());
  }

  @override
  void dispose() {
    _poll?.cancel();
    _lifecycle.dispose();
    super.dispose();
  }

  /// While unpaid, poll: the order changes only when the gateway's webhook arrives.
  void _syncPolling(OrderOut? order) {
    final pending = order?.status.value == 'pending_payment';
    if (pending && _poll == null) {
      _poll = Timer.periodic(const Duration(seconds: 3), (_) => ref.invalidate(orderProvider(widget.id)));
    } else if (!pending) {
      _poll?.cancel();
      _poll = null;
    }
  }

  Future<void> _pay() async {
    setState(() => _busy = true);
    try {
      final res = await ref.read(apiProvider).getOrdersApi().startPaymentApiV1OrdersOrderIdPaymentsPost(
        orderId: widget.id,
        idempotencyKey: newIdempotencyKey(),
      );
      final url = res.data?.checkoutUrl;
      if (url == null) throw ApiFailure('no_checkout', 'This payment method is not available in the app yet.');
      final opened = await launchUrl(Uri.parse(url), mode: LaunchMode.inAppBrowserView);
      if (!opened) throw ApiFailure('no_browser', 'Could not open the payment page.');
    } catch (e) {
      if (mounted) showFailure(context, e);
    } finally {
      if (mounted) setState(() => _busy = false);
      ref.invalidate(orderProvider(widget.id));
    }
  }

  Future<void> _cancel() async {
    final ok = await showDialog<bool>(
      context: context,
      builder: (c) => AlertDialog(
        title: const Text('Cancel this order?'),
        content: const Text('Items go back on sale. This cannot be undone.'),
        actions: [
          TextButton(onPressed: () => c.pop(false), child: const Text('Keep order')),
          TextButton(onPressed: () => c.pop(true), child: const Text('Cancel order')),
        ],
      ),
    );
    if (ok != true) return;
    setState(() => _busy = true);
    try {
      await ref.read(apiProvider).getOrdersApi().cancelOrderApiV1OrdersOrderIdCancelPost(
        orderId: widget.id,
        idempotencyKey: newIdempotencyKey(),
      );
    } catch (e) {
      if (mounted) showFailure(context, e);
    } finally {
      if (mounted) setState(() => _busy = false);
      ref.invalidate(orderProvider(widget.id));
      ref.invalidate(ordersProvider);
    }
  }

  @override
  Widget build(BuildContext context) {
    final order = ref.watch(orderProvider(widget.id));
    _syncPolling(order.value);
    return Scaffold(
      appBar: AppBar(title: Text(order.value?.number ?? 'Order')),
      body: order.when(
        skipLoadingOnRefresh: true,
        loading: () => const Center(child: CircularProgressIndicator()),
        error: (e, _) => Center(child: Text(ApiFailure.from(e).message)),
        data: (o) => _body(o),
      ),
    );
  }

  Widget _body(OrderOut o) {
    final status = o.status.value;
    final (tone, label) = orderState(status);
    final g = o.gst;
    final pending = status == 'pending_payment';
    final cancellable = pending || status == 'confirmed';
    Widget row(String l, String v, {bool bold = false, bool muted = false}) => Padding(
      padding: const EdgeInsets.symmetric(vertical: 3),
      child: Row(
        children: [
          Expanded(child: Text(l, style: TextStyle(color: muted ? Palette.inkTertiary : Palette.inkSecondary, fontSize: muted ? 13 : 14))),
          Text(v, style: TextStyle(fontFeatures: tabular, fontWeight: bold ? FontWeight.w700 : FontWeight.w400, fontSize: bold ? 17 : 14)),
        ],
      ),
    );
    Widget box(Widget child) => Container(
      margin: const EdgeInsets.only(bottom: 12),
      padding: const EdgeInsets.all(14),
      decoration: BoxDecoration(color: Palette.surface, border: Border.all(color: Palette.line), borderRadius: const BorderRadius.all(Radii.xxl)),
      child: child,
    );
    Widget notice(Tone t, String text) => Container(
      margin: const EdgeInsets.only(bottom: 12),
      padding: const EdgeInsets.all(12),
      decoration: BoxDecoration(color: t.bg, border: Border.all(color: t.border), borderRadius: const BorderRadius.all(Radii.xl)),
      child: Text(text, style: TextStyle(color: t.fg)),
    );
    final payment = o.payment;
    return RefreshIndicator(
      onRefresh: () => ref.refresh(orderProvider(widget.id).future),
      child: ListView(
        padding: const EdgeInsets.all(16),
        children: [
          Row(children: [StatusPill(tone, label), const SizedBox(width: 8), Text(formatWhen(o.createdAt), style: const TextStyle(color: Palette.inkTertiary, fontSize: 12))]),
          const SizedBox(height: 12),
          if (status == 'confirmed') notice(Tone.info, 'Order placed. Pay ${formatInr(o.total.amount)} in cash when it arrives.'),
          if (status == 'paid') notice(Tone.ok, 'Payment received. Your order is confirmed.'),
          if (status == 'fulfilled') notice(Tone.ok, 'Delivered. Thank you for shopping with us!'),
          if (pending)
            notice(
              Tone.warning,
              'Awaiting payment${o.paymentExpiresAt != null ? ' until ${DateFormat('h:mm a').format(o.paymentExpiresAt!.toLocal())}' : ''}. '
              'Unpaid orders are cancelled and the items released. This screen updates automatically.',
            ),
          if (status == 'cancelled' && o.cancellationReason != null)
            notice(Tone.neutral, _cancelReasons[o.cancellationReason!.value] ?? 'Cancelled.'),
          if (o.refundDue) notice(Tone.info, 'A payment was received for this cancelled order. It will be refunded.'),
          if (pending)
            Padding(
              padding: const EdgeInsets.only(bottom: 8),
              child: FilledButton.icon(
                onPressed: _busy ? null : _pay,
                icon: const Icon(LucideIcons.wallet, size: 18),
                label: Text('Pay now · ${formatInr(o.total.amount)}'),
              ),
            ),
          if (cancellable)
            Padding(
              padding: const EdgeInsets.only(bottom: 12),
              child: OutlinedButton(onPressed: _busy ? null : _cancel, child: const Text('Cancel order')),
            ),
          box(
            Column(
              children: [
                for (final i in o.items)
                  Padding(
                    padding: const EdgeInsets.symmetric(vertical: 6),
                    child: Row(
                      crossAxisAlignment: CrossAxisAlignment.start,
                      children: [
                        Expanded(
                          child: Column(
                            crossAxisAlignment: CrossAxisAlignment.start,
                            children: [
                              Text(i.title, style: const TextStyle(fontWeight: FontWeight.w600)),
                              Text(
                                '${formatInr(i.unitPrice.amount)} × ${i.quantity} · GST ${i.gstRateBps / 100}%',
                                style: const TextStyle(color: Palette.inkSecondary, fontSize: 12.5, fontFeatures: tabular),
                              ),
                            ],
                          ),
                        ),
                        Text(formatInr(i.lineTotal.amount), style: const TextStyle(fontWeight: FontWeight.w600, fontFeatures: tabular)),
                      ],
                    ),
                  ),
              ],
            ),
          ),
          box(
            Column(
              children: [
                row('Subtotal', formatInr(o.subtotal.amount)),
                row('Delivery', o.deliveryCharge.amount == 0 ? 'FREE' : formatInr(o.deliveryCharge.amount)),
                const Divider(height: 18),
                row('Total', formatInr(o.total.amount), bold: true),
                row('GST included', formatInr(g.total.amount), muted: true),
                if (g.supplyType.value == 'intra_state') ...[
                  row('  CGST', formatInr(g.cgst.amount), muted: true),
                  row('  SGST', formatInr(g.sgst.amount), muted: true),
                ] else
                  row('  IGST', formatInr(g.igst.amount), muted: true),
              ],
            ),
          ),
          box(
            Row(
              children: [
                const Icon(LucideIcons.wallet, size: 18, color: Palette.primary),
                const SizedBox(width: 10),
                Expanded(child: Text(o.paymentMethod.value == 'cod' ? 'Cash on Delivery' : 'Online payment')),
                Text(
                  payment == null ? 'Not started' : switch (payment.status.value) {
                    'succeeded' => 'Paid',
                    'failed' => 'Failed',
                    'requires_action' || 'processing' => 'Waiting',
                    final s => s,
                  },
                  style: const TextStyle(fontWeight: FontWeight.w600),
                ),
              ],
            ),
          ),
          box(
            Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                const Text('Delivery address', style: TextStyle(fontWeight: FontWeight.w600)),
                const SizedBox(height: 4),
                Text(o.shippingAddress.fullName),
                Text([o.shippingAddress.line1, o.shippingAddress.line2].whereType<String>().join(', ')),
                Text('${o.shippingAddress.city}, ${o.shippingAddress.stateName} ${o.shippingAddress.pincode}'),
                Text(o.shippingAddress.phone, style: const TextStyle(color: Palette.inkSecondary)),
              ],
            ),
          ),
        ],
      ),
    );
  }
}
