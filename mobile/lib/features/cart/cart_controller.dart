import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:storefront_api/storefront_api.dart';

import '../../core/api/api_client.dart';
import '../../core/api/api_failure.dart';
import '../../core/auth/auth_controller.dart';

/// The signed-in user's cart (null when signed out). Prices are always live (SOT §4 "Cart").
class CartController extends AsyncNotifier<CartOut?> {
  String? _busy;

  /// The variant currently being updated (for disabling its stepper).
  String? get busyVariant => _busy;

  @override
  Future<CartOut?> build() async {
    final user = await ref.watch(authProvider.future);
    if (user == null) return null;
    try {
      return (await ref.read(apiProvider).getCartApi().getCartApiV1CartGet()).data;
    } catch (e) {
      throw ApiFailure.from(e);
    }
  }

  int quantityOf(String variantId) =>
      state.value?.items.where((i) => i.variantId == variantId).firstOrNull?.quantity ?? 0;

  /// Sets (not adds) a quantity; 0 removes the line. Throws [ApiFailure] for the UI to show.
  Future<void> setQuantity(String variantId, int quantity) async {
    final cart = ref.read(apiProvider).getCartApi();
    _busy = variantId;
    state = AsyncData(state.value); // notify listeners about the busy variant
    try {
      final res = quantity <= 0
          ? await cart.removeItemApiV1CartItemsVariantIdDelete(variantId: variantId)
          : await cart.setItemApiV1CartItemsVariantIdPut(
              variantId: variantId,
              setQuantity: SetQuantity(quantity: quantity),
            );
      state = AsyncData(res.data);
    } catch (e) {
      final failure = ApiFailure.from(e);
      ref.invalidateSelf(); // reload the truth (stock may have changed)
      throw failure;
    } finally {
      _busy = null;
    }
  }
}

final cartProvider = AsyncNotifierProvider<CartController, CartOut?>(CartController.new);
