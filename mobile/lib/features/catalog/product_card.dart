import 'package:go_router/go_router.dart';
import 'package:material_ui/material_ui.dart';
import 'package:storefront_api/storefront_api.dart';

import '../../core/money.dart';
import '../../core/theme/app_theme.dart';
import '../../core/theme/tokens.dart';
import '../cart/add_to_cart.dart';
import 'widgets.dart';

const lowStock = 5;

class ProductCard extends StatelessWidget {
  const ProductCard({super.key, required this.item});

  final ProductListItem item;

  @override
  Widget build(BuildContext context) {
    final v = item.defaultVariant;
    final badge = item.badges.isEmpty ? null : item.badges.first.value;
    return Material(
      color: Palette.surface,
      shape: const RoundedRectangleBorder(
        borderRadius: BorderRadius.all(Radii.xxl),
        side: BorderSide(color: Palette.line),
      ),
      clipBehavior: Clip.antiAlias,
      child: InkWell(
        onTap: () => context.push('/product/${item.slug}'),
        child: Padding(
          padding: const EdgeInsets.all(8),
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              Stack(
                children: [
                  ProductImage(image: item.image, title: item.title, categorySlug: item.category?.slug),
                  if (badge != null) Positioned(top: 8, left: 8, child: ProductBadge(badge)),
                ],
              ),
              const SizedBox(height: 10),
              Text(
                [if (item.category != null) item.category!.name.toUpperCase(), v.name].join(' · '),
                maxLines: 1,
                overflow: TextOverflow.ellipsis,
                style: const TextStyle(
                  fontSize: 10.5,
                  letterSpacing: .6,
                  fontWeight: FontWeight.w600,
                  color: Palette.inkSecondary,
                ),
              ),
              const SizedBox(height: 4),
              Text(
                item.title,
                maxLines: 2,
                overflow: TextOverflow.ellipsis,
                style: const TextStyle(fontWeight: FontWeight.w600, height: 1.25),
              ),
              if (item.shortNote != null)
                Padding(
                  padding: const EdgeInsets.only(top: 2),
                  child: Text(
                    item.shortNote!,
                    maxLines: 1,
                    overflow: TextOverflow.ellipsis,
                    style: const TextStyle(fontSize: 12.5, color: Palette.inkSecondary),
                  ),
                ),
              const Spacer(),
              if (v.inStock && v.availableQuantity <= lowStock)
                Padding(padding: const EdgeInsets.only(bottom: 6), child: LowStockPill(v.availableQuantity)),
              Text.rich(
                TextSpan(
                  children: [
                    TextSpan(
                      text: formatInr(v.price.amount),
                      style: const TextStyle(fontWeight: FontWeight.w700, fontSize: 16, fontFeatures: tabular),
                    ),
                    TextSpan(
                      text: ' / ${item.unitLabel}',
                      style: const TextStyle(fontSize: 12.5, color: Palette.inkSecondary),
                    ),
                  ],
                ),
              ),
              const SizedBox(height: 8),
              AddToCart(variantId: v.id, available: v.availableQuantity, expand: true),
            ],
          ),
        ),
      ),
    );
  }
}
