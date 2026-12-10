import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:go_router/go_router.dart';
import 'package:lucide_icons_flutter/lucide_icons.dart';
import 'package:material_ui/material_ui.dart';

import '../../core/api/api_failure.dart';
import '../../core/auth/auth_controller.dart';
import '../catalog/widgets.dart';
import 'cart_controller.dart';

const _maxPerItem = 10; // API default; the cart response carries the live value

void showFailure(BuildContext context, Object error) {
  ScaffoldMessenger.of(context).showSnackBar(
    SnackBar(content: Text(ApiFailure.from(error).message), behavior: SnackBarBehavior.floating),
  );
}

/// "Add to cart" that turns into an inline − n + stepper once the variant is in the cart.
class AddToCart extends ConsumerWidget {
  const AddToCart({super.key, required this.variantId, required this.available, this.expand = false});

  final String variantId;
  final int available;
  final bool expand;

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final cart = ref.watch(cartProvider);
    final controller = ref.read(cartProvider.notifier);
    final qty = controller.quantityOf(variantId);
    final busy = controller.busyVariant == variantId;
    final max = [cart.value?.maxQuantityPerItem ?? _maxPerItem, available].reduce((a, b) => a < b ? a : b);

    Future<void> set(int q) async {
      if (ref.read(authProvider).value == null) {
        context.push('/sign-in');
        return;
      }
      try {
        await controller.setQuantity(variantId, q);
      } catch (e) {
        if (context.mounted) showFailure(context, e);
      }
    }

    if (available <= 0) {
      return OutlinedButton(onPressed: null, child: const Text('Out of stock'));
    }
    if (qty > 0) {
      return QuantityStepper(
        value: qty,
        min: 0,
        max: qty > max ? qty : max,
        enabled: !busy,
        compact: true,
        onChanged: set,
      );
    }
    final button = FilledButton.icon(
      onPressed: busy ? null : () => set(1),
      icon: const Icon(LucideIcons.shoppingBag, size: 16),
      label: Text(busy ? 'Adding…' : 'Add'),
    );
    return expand ? SizedBox(width: double.infinity, child: button) : button;
  }
}
