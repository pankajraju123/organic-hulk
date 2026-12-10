import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:lucide_icons_flutter/lucide_icons.dart';
import 'package:material_ui/material_ui.dart';

import '../../core/api/api_failure.dart';
import '../../core/config.dart';
import '../../core/theme/app_theme.dart';
import '../../core/theme/tokens.dart';
import 'catalog_providers.dart';
import 'product_card.dart';
import 'widgets.dart';

const _sorts = {
  'featured': 'Featured',
  'newest': 'Newest',
  'price_asc': 'Price: Low to High',
  'price_desc': 'Price: High to Low',
};

class HomeScreen extends ConsumerStatefulWidget {
  const HomeScreen({super.key});

  @override
  ConsumerState<HomeScreen> createState() => _HomeScreenState();
}

class _HomeScreenState extends ConsumerState<HomeScreen> {
  var _query = const CatalogQuery();
  final _search = TextEditingController();

  @override
  void dispose() {
    _search.dispose();
    super.dispose();
  }

  void _submitSearch(String value) {
    final q = value.trim();
    setState(() => _query = _query.copyWith(q: q.isEmpty ? null : q));
  }

  @override
  Widget build(BuildContext context) {
    final categories = ref.watch(categoriesProvider);
    final products = ref.watch(productsProvider(_query));

    return Scaffold(
      body: RefreshIndicator(
        onRefresh: () async {
          ref.invalidate(categoriesProvider);
          ref.invalidate(productsProvider(_query));
          await ref.read(productsProvider(_query).future).catchError((_) => <Never>[]);
        },
        child: CustomScrollView(
          slivers: [
            SliverAppBar(
              pinned: true,
              title: Row(
                children: [
                  const CircleAvatar(
                    radius: 15,
                    backgroundColor: Palette.primary,
                    child: Icon(LucideIcons.leaf, size: 16, color: Palette.onPrimary),
                  ),
                  const SizedBox(width: 10),
                  Text(AppConfig.brandName, style: display(21)),
                ],
              ),
              bottom: PreferredSize(
                preferredSize: const Size.fromHeight(64),
                child: Padding(
                  padding: const EdgeInsets.fromLTRB(16, 0, 16, 12),
                  child: TextField(
                    controller: _search,
                    textInputAction: TextInputAction.search,
                    onSubmitted: _submitSearch,
                    decoration: InputDecoration(
                      hintText: 'Search rice, ghee, honey…',
                      prefixIcon: const Icon(LucideIcons.search, size: 18),
                      isDense: true,
                      suffixIcon: _query.q == null
                          ? null
                          : IconButton(
                              tooltip: 'Clear search',
                              icon: const Icon(LucideIcons.x, size: 18),
                              onPressed: () {
                                _search.clear();
                                _submitSearch('');
                              },
                            ),
                    ),
                  ),
                ),
              ),
            ),
            const SliverToBoxAdapter(child: _DeliveryStrip()),
            SliverToBoxAdapter(
              child: SizedBox(
                height: 56,
                child: categories.when(
                  data: (list) => ListView(
                    scrollDirection: Axis.horizontal,
                    padding: const EdgeInsets.symmetric(horizontal: 16, vertical: 8),
                    children: [
                      _CategoryChip(
                        label: 'All',
                        icon: LucideIcons.layoutGrid,
                        selected: _query.category == null,
                        onTap: () => setState(() => _query = _query.copyWith(category: null)),
                      ),
                      for (final c in list)
                        _CategoryChip(
                          label: c.name,
                          icon: categoryIcon(c.slug),
                          selected: _query.category == c.slug,
                          onTap: () => setState(() => _query = _query.copyWith(category: c.slug)),
                        ),
                    ],
                  ),
                  loading: () => const SizedBox.shrink(),
                  error: (_, _) => const SizedBox.shrink(),
                ),
              ),
            ),
            SliverToBoxAdapter(
              child: Padding(
                padding: const EdgeInsets.fromLTRB(16, 8, 8, 4),
                child: Row(
                  children: [
                    Expanded(child: Text(_query.q == null ? 'Everything in stock' : 'Results for “${_query.q}”', style: display(20))),
                    PopupMenuButton<String>(
                      tooltip: 'Sort',
                      initialValue: _query.sort,
                      onSelected: (s) => setState(() => _query = _query.copyWith(sort: s)),
                      itemBuilder: (_) => [
                        for (final e in _sorts.entries) PopupMenuItem(value: e.key, child: Text(e.value)),
                      ],
                      child: Padding(
                        padding: const EdgeInsets.all(8),
                        child: Row(
                          children: [
                            Text(_sorts[_query.sort]!, style: const TextStyle(fontSize: 13, color: Palette.inkSecondary)),
                            const SizedBox(width: 4),
                            const Icon(LucideIcons.chevronDown, size: 16, color: Palette.inkSecondary),
                          ],
                        ),
                      ),
                    ),
                  ],
                ),
              ),
            ),
            products.when(
              data: (items) => items.isEmpty
                  ? const SliverFillRemaining(
                      hasScrollBody: false,
                      child: Center(child: Text('Nothing matches that yet.')),
                    )
                  : SliverPadding(
                      padding: const EdgeInsets.fromLTRB(16, 8, 16, 24),
                      sliver: SliverGrid.builder(
                        itemCount: items.length,
                        gridDelegate: const SliverGridDelegateWithMaxCrossAxisExtent(
                          maxCrossAxisExtent: 240,
                          mainAxisSpacing: 12,
                          crossAxisSpacing: 12,
                          mainAxisExtent: 430,
                        ),
                        itemBuilder: (_, i) => ProductCard(item: items[i]),
                      ),
                    ),
              loading: () => const SliverFillRemaining(child: Center(child: CircularProgressIndicator())),
              error: (e, _) => SliverFillRemaining(
                hasScrollBody: false,
                child: _ErrorState(
                  message: ApiFailure.from(e).message,
                  onRetry: () => ref.invalidate(productsProvider(_query)),
                ),
              ),
            ),
          ],
        ),
      ),
    );
  }
}

class _DeliveryStrip extends StatelessWidget {
  const _DeliveryStrip();

  @override
  Widget build(BuildContext context) => Container(
    margin: const EdgeInsets.fromLTRB(16, 4, 16, 0),
    padding: const EdgeInsets.symmetric(horizontal: 14, vertical: 12),
    decoration: const BoxDecoration(color: Palette.primary, borderRadius: BorderRadius.all(Radii.xxl)),
    child: const Row(
      children: [
        Icon(LucideIcons.truck, size: 18, color: Color(0xFFE8A15C)),
        SizedBox(width: 10),
        Expanded(
          child: Text(
            'Free delivery over ₹499 · COD up to ₹2,000 · Prices include GST',
            style: TextStyle(color: Palette.onPrimary, fontSize: 13),
          ),
        ),
      ],
    ),
  );
}

class _CategoryChip extends StatelessWidget {
  const _CategoryChip({required this.label, required this.icon, required this.selected, required this.onTap});

  final String label;
  final IconData icon;
  final bool selected;
  final VoidCallback onTap;

  @override
  Widget build(BuildContext context) => Padding(
    padding: const EdgeInsets.only(right: 8),
    child: ChoiceChip(
      selected: selected,
      onSelected: (_) => onTap(),
      showCheckmark: false,
      avatar: Icon(icon, size: 16, color: selected ? Palette.onPrimary : Palette.primary),
      label: Text(label),
      labelStyle: TextStyle(color: selected ? Palette.onPrimary : Palette.ink, fontWeight: FontWeight.w500),
    ),
  );
}

class _ErrorState extends StatelessWidget {
  const _ErrorState({required this.message, required this.onRetry});

  final String message;
  final VoidCallback onRetry;

  @override
  Widget build(BuildContext context) => Padding(
    padding: const EdgeInsets.all(24),
    child: Column(
      mainAxisAlignment: MainAxisAlignment.center,
      children: [
        Icon(LucideIcons.wifiOff, size: 36, color: Tone.error.fg),
        const SizedBox(height: 12),
        Text(message, textAlign: TextAlign.center),
        const SizedBox(height: 16),
        OutlinedButton(onPressed: onRetry, child: const Text('Try again')),
      ],
    ),
  );
}
