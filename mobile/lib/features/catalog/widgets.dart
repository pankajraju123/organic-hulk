import 'package:flutter_svg/flutter_svg.dart';
import 'package:lucide_icons_flutter/lucide_icons.dart';
import 'package:material_ui/material_ui.dart';
import 'package:storefront_api/storefront_api.dart';

import '../../core/theme/app_theme.dart';
import '../../core/theme/tokens.dart';

IconData categoryIcon(String? slug) => switch (slug) {
  'grains-rice' => LucideIcons.wheat,
  'oils-ghee' => LucideIcons.droplets,
  'honey-sweeteners' => LucideIcons.hexagon,
  'handloom' => LucideIcons.shirt,
  'personal-care' => LucideIcons.sparkles,
  'kitchen-home' => LucideIcons.cookingPot,
  _ => LucideIcons.leaf,
};

/// Product image in a fixed aspect box (no layout jump). SVG illustrations and photos both
/// work; without an image, a stone tile with the category icon is shown.
class ProductImage extends StatelessWidget {
  const ProductImage({
    super.key,
    required this.image,
    required this.title,
    this.categorySlug,
    this.aspectRatio = 4 / 5,
    this.radius = Radii.xl,
  });

  final ProductImageOut? image;
  final String title;
  final String? categorySlug;
  final double aspectRatio;
  final Radius radius;

  @override
  Widget build(BuildContext context) {
    final img = image;
    final placeholder = ColoredBox(
      color: Palette.surface,
      child: Center(
        child: Icon(categoryIcon(categorySlug), size: 48, color: Palette.primary.withValues(alpha: .6)),
      ),
    );
    Widget child = placeholder;
    if (img != null) {
      child = img.url.toLowerCase().endsWith('.svg')
          ? SvgPicture.network(img.url, fit: BoxFit.cover, placeholderBuilder: (_) => placeholder)
          : Image.network(img.url, fit: BoxFit.cover, errorBuilder: (_, _, _) => placeholder);
    }
    return Semantics(
      image: true,
      label: img?.alt ?? title,
      child: ClipRRect(
        borderRadius: BorderRadius.all(radius),
        child: AspectRatio(aspectRatio: aspectRatio, child: ExcludeSemantics(child: child)),
      ),
    );
  }
}

const _badgeLabels = {
  'organic': 'Organic',
  'best_seller': 'Best seller',
  'bulk_save': 'Bulk save',
  'new_arrival': 'New',
};

class ProductBadge extends StatelessWidget {
  const ProductBadge(this.badge, {super.key});

  final String badge;

  @override
  Widget build(BuildContext context) {
    final (bg, fg) = switch (badge) {
      'organic' => (Tone.ok.bg, Tone.ok.fg),
      'best_seller' => (Palette.primary, Palette.onPrimary),
      'bulk_save' => (Palette.accentTint, Palette.accentInk),
      _ => (Palette.raised, Palette.ink),
    };
    return Container(
      padding: const EdgeInsets.symmetric(horizontal: 10, vertical: 4),
      decoration: ShapeDecoration(color: bg, shape: StadiumBorder(side: BorderSide(color: bg == Palette.raised ? Palette.line : bg))),
      child: Text(
        _badgeLabels[badge] ?? badge,
        style: TextStyle(fontSize: 12, fontWeight: FontWeight.w600, color: fg),
      ),
    );
  }
}

class LowStockPill extends StatelessWidget {
  const LowStockPill(this.count, {super.key});

  final int count;

  @override
  Widget build(BuildContext context) => Container(
    padding: const EdgeInsets.symmetric(horizontal: 10, vertical: 4),
    decoration: const ShapeDecoration(color: Palette.accentTint, shape: StadiumBorder()),
    child: Text(
      'Only $count left',
      style: const TextStyle(fontSize: 12, fontWeight: FontWeight.w600, color: Palette.accentInk),
    ),
  );
}

/// Pill-shaped − n + control with ≥ 44 px targets.
class QuantityStepper extends StatelessWidget {
  const QuantityStepper({
    super.key,
    required this.value,
    required this.max,
    required this.onChanged,
    this.min = 1,
    this.enabled = true,
    this.compact = false,
  });

  final int value;
  final int min;
  final int max;
  final bool enabled;
  final bool compact;
  final ValueChanged<int> onChanged;

  @override
  Widget build(BuildContext context) {
    final size = compact ? 40.0 : 48.0;
    return DecoratedBox(
      decoration: const ShapeDecoration(
        color: Palette.raised,
        shape: StadiumBorder(side: BorderSide(color: Palette.lineStrong)),
      ),
      child: Row(
        mainAxisSize: MainAxisSize.min,
        children: [
          IconButton(
            constraints: BoxConstraints.tight(Size(size, size)),
            tooltip: value <= min && min == 0 ? 'Remove' : 'Decrease quantity',
            onPressed: enabled && value > min ? () => onChanged(value - 1) : null,
            icon: const Icon(LucideIcons.minus, size: 18),
          ),
          SizedBox(
            width: 28,
            child: Text(
              '$value',
              textAlign: TextAlign.center,
              style: const TextStyle(fontWeight: FontWeight.w600, fontFeatures: tabular),
            ),
          ),
          IconButton(
            constraints: BoxConstraints.tight(Size(size, size)),
            tooltip: 'Increase quantity',
            onPressed: enabled && value < max ? () => onChanged(value + 1) : null,
            icon: const Icon(LucideIcons.plus, size: 18),
          ),
        ],
      ),
    );
  }
}
