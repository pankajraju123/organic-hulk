import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:go_router/go_router.dart';
import 'package:lucide_icons_flutter/lucide_icons.dart';
import 'package:material_ui/material_ui.dart';
import 'package:storefront_api/storefront_api.dart';

import '../../core/api/api_failure.dart';
import '../../core/money.dart';
import '../../core/theme/app_theme.dart';
import '../../core/theme/tokens.dart';
import '../cart/add_to_cart.dart';
import 'catalog_providers.dart';
import 'product_card.dart';
import 'widgets.dart';

class ProductScreen extends ConsumerStatefulWidget {
  const ProductScreen({super.key, required this.slug});

  final String slug;

  @override
  ConsumerState<ProductScreen> createState() => _ProductScreenState();
}

class _ProductScreenState extends ConsumerState<ProductScreen> {
  String? _variantId;

  @override
  Widget build(BuildContext context) {
    final product = ref.watch(productProvider(widget.slug));
    return Scaffold(
      appBar: AppBar(
        title: Text(product.value?.category?.name ?? ''),
        actions: [
          IconButton(
            tooltip: 'Cart',
            icon: const Icon(LucideIcons.shoppingBag),
            onPressed: () => context.go('/cart'),
          ),
        ],
      ),
      body: product.when(
        loading: () => const Center(child: CircularProgressIndicator()),
        error: (e, _) => Center(
          child: Padding(padding: const EdgeInsets.all(24), child: Text(ApiFailure.from(e).message)),
        ),
        data: (p) => _body(p),
      ),
    );
  }

  Widget _body(ProductDetail p) {
    final variant = p.variants.firstWhere(
      (v) => v.id == _variantId,
      orElse: () => p.variants.firstWhere((v) => v.inStock, orElse: () => p.variants.first),
    );
    final related = ref.watch(relatedProvider(p.slug));
    return ListView(
      padding: const EdgeInsets.fromLTRB(16, 8, 16, 32),
      children: [
        ProductImage(
          image: p.images.isEmpty ? null : p.images.first,
          title: p.title,
          categorySlug: p.category?.slug,
          radius: Radii.xxxl,
        ),
        const SizedBox(height: 16),
        Wrap(spacing: 6, runSpacing: 6, children: [for (final b in p.badges) ProductBadge(b.value)]),
        const SizedBox(height: 10),
        Text(p.title, style: display(28)),
        if (p.shortNote != null) ...[
          const SizedBox(height: 6),
          Text(p.shortNote!, style: const TextStyle(fontSize: 16, color: Palette.inkSecondary)),
        ],
        const SizedBox(height: 16),
        Text.rich(
          TextSpan(
            children: [
              TextSpan(
                text: formatInr(variant.price.amount),
                style: const TextStyle(fontSize: 28, fontWeight: FontWeight.w700, fontFeatures: tabular),
              ),
              TextSpan(text: '  / ${p.unitLabel} · ${variant.name}', style: const TextStyle(color: Palette.inkSecondary)),
            ],
          ),
        ),
        const Text('Inclusive of all taxes', style: TextStyle(fontSize: 13, color: Palette.inkSecondary)),
        if (p.variants.length > 1) ...[
          const SizedBox(height: 20),
          const Text('Pack size', style: TextStyle(fontWeight: FontWeight.w600, color: Palette.inkSecondary)),
          const SizedBox(height: 8),
          Wrap(
            spacing: 8,
            runSpacing: 8,
            children: [
              for (final v in p.variants)
                ChoiceChip(
                  selected: v.id == variant.id,
                  showCheckmark: false,
                  onSelected: (_) => setState(() => _variantId = v.id),
                  label: Column(
                    mainAxisSize: MainAxisSize.min,
                    children: [
                      Text(v.name, style: const TextStyle(fontWeight: FontWeight.w600)),
                      Text(v.inStock ? formatInr(v.price.amount) : 'Out of stock', style: const TextStyle(fontSize: 12)),
                    ],
                  ),
                  labelStyle: TextStyle(color: v.id == variant.id ? Palette.onPrimary : Palette.ink),
                  shape: const RoundedRectangleBorder(borderRadius: BorderRadius.all(Radii.xl)),
                ),
            ],
          ),
        ],
        const SizedBox(height: 16),
        if (variant.inStock && variant.availableQuantity <= lowStock)
          Padding(padding: const EdgeInsets.only(bottom: 12), child: Align(alignment: Alignment.centerLeft, child: LowStockPill(variant.availableQuantity))),
        AddToCart(variantId: variant.id, available: variant.availableQuantity, expand: true),
        if (p.tags.isNotEmpty) ...[
          const SizedBox(height: 28),
          const _Eyebrow('Highlights'),
          Wrap(
            spacing: 8,
            runSpacing: 8,
            children: [
              for (final t in p.tags)
                Chip(label: Text(t), backgroundColor: Palette.raised, side: const BorderSide(color: Palette.line)),
            ],
          ),
        ],
        if (p.description != null) ...[
          const SizedBox(height: 28),
          const _Eyebrow('About this product'),
          Text(p.description!, style: const TextStyle(height: 1.5)),
        ],
        const SizedBox(height: 28),
        const _Eyebrow('Specifications'),
        _SpecTable(rows: [
          for (final s in p.specs) (s.label, s.value),
          ('Pack size', variant.name),
          ('GST', '${variant.gstRateBps / 100}% included (${formatInr(variant.gstIncluded.amount)} per ${p.unitLabel})'),
          if (p.gst.hsnCode != null) ('HSN', p.gst.hsnCode!),
          ('SKU', variant.sku),
        ]),
        ...related.maybeWhen(
          data: (items) => items.isEmpty
              ? const <Widget>[]
              : [
                  const SizedBox(height: 32),
                  Text('You may also like', style: display(22)),
                  const SizedBox(height: 12),
                  SizedBox(
                    height: 430,
                    child: ListView.separated(
                      scrollDirection: Axis.horizontal,
                      itemCount: items.length,
                      separatorBuilder: (_, _) => const SizedBox(width: 12),
                      itemBuilder: (_, i) => SizedBox(width: 190, child: ProductCard(item: items[i])),
                    ),
                  ),
                ],
          orElse: () => const <Widget>[],
        ),
      ],
    );
  }
}

class _Eyebrow extends StatelessWidget {
  const _Eyebrow(this.text);

  final String text;

  @override
  Widget build(BuildContext context) => Padding(
    padding: const EdgeInsets.only(bottom: 10),
    child: Text(
      text.toUpperCase(),
      style: const TextStyle(fontSize: 12, letterSpacing: 1, fontWeight: FontWeight.w600, color: Palette.inkTertiary),
    ),
  );
}

class _SpecTable extends StatelessWidget {
  const _SpecTable({required this.rows});

  final List<(String, String)> rows;

  @override
  Widget build(BuildContext context) => DecoratedBox(
    decoration: BoxDecoration(border: Border.all(color: Palette.line), borderRadius: const BorderRadius.all(Radii.xxl)),
    child: Column(
      children: [
        for (final (i, (label, value)) in rows.indexed)
          Container(
            color: i.isOdd ? Palette.surface : null,
            padding: const EdgeInsets.symmetric(horizontal: 14, vertical: 12),
            child: Row(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                SizedBox(
                  width: 110,
                  child: Text(label, style: const TextStyle(color: Palette.inkSecondary, fontWeight: FontWeight.w500)),
                ),
                Expanded(child: Text(value)),
              ],
            ),
          ),
      ],
    ),
  );
}
