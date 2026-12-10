import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:storefront_api/storefront_api.dart';

import '../../core/api/api_client.dart';
import '../../core/api/api_failure.dart';

/// Filters for the catalog grid (same params as the web: SOT §4 "Catalog").
class CatalogQuery {
  const CatalogQuery({this.category, this.q, this.sort = 'featured'});

  final String? category;
  final String? q;
  final String sort;

  CatalogQuery copyWith({Object? category = _keep, Object? q = _keep, String? sort}) => CatalogQuery(
    category: category == _keep ? this.category : category as String?,
    q: q == _keep ? this.q : q as String?,
    sort: sort ?? this.sort,
  );

  @override
  bool operator ==(Object other) =>
      other is CatalogQuery && other.category == category && other.q == q && other.sort == sort;

  @override
  int get hashCode => Object.hash(category, q, sort);
}

const _keep = Object();

final categoriesProvider = FutureProvider<List<CategoryOut>>((ref) async {
  try {
    return (await ref.watch(apiProvider).getCatalogApi().listCategoriesApiV1CategoriesGet()).data!.data;
  } catch (e) {
    throw ApiFailure.from(e);
  }
});

/// First page of products for a query (up to 40; "load more" can come later).
final productsProvider = FutureProvider.family<List<ProductListItem>, CatalogQuery>((ref, query) async {
  try {
    final res = await ref.watch(apiProvider).getCatalogApi().listProductsApiV1ProductsGet(
      limit: 40,
      sort: query.sort,
      category: query.category,
      q: query.q,
    );
    return res.data!.data;
  } catch (e) {
    throw ApiFailure.from(e);
  }
});

final productProvider = FutureProvider.family<ProductDetail, String>((ref, slug) async {
  try {
    return (await ref.watch(apiProvider).getCatalogApi().getProductApiV1ProductsSlugGet(slug: slug)).data!;
  } catch (e) {
    throw ApiFailure.from(e);
  }
});

final relatedProvider = FutureProvider.family<List<ProductListItem>, String>((ref, slug) async {
  try {
    final res = await ref
        .watch(apiProvider)
        .getCatalogApi()
        .relatedProductsApiV1ProductsSlugRelatedGet(slug: slug, limit: 4);
    return res.data!.data;
  } catch (e) {
    throw ApiFailure.from(e);
  }
});
