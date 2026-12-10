import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:go_router/go_router.dart';
import 'package:lucide_icons_flutter/lucide_icons.dart';
import 'package:material_ui/material_ui.dart';

import 'features/account/account_screen.dart';
import 'features/addresses/addresses.dart';
import 'features/auth/sign_in_screen.dart';
import 'features/cart/cart_controller.dart';
import 'features/cart/cart_screen.dart';
import 'features/catalog/home_screen.dart';
import 'features/catalog/product_screen.dart';
import 'features/checkout/checkout_screen.dart';
import 'features/orders/orders.dart';

final routerProvider = Provider<GoRouter>((ref) {
  return GoRouter(
    routes: [
      StatefulShellRoute.indexedStack(
        builder: (context, state, shell) => _Shell(shell: shell),
        branches: [
          StatefulShellBranch(routes: [GoRoute(path: '/', builder: (_, _) => const HomeScreen())]),
          StatefulShellBranch(routes: [GoRoute(path: '/cart', builder: (_, _) => const CartScreen())]),
          StatefulShellBranch(routes: [GoRoute(path: '/orders', builder: (_, _) => const OrdersScreen())]),
          StatefulShellBranch(routes: [GoRoute(path: '/account', builder: (_, _) => const AccountScreen())]),
        ],
      ),
      GoRoute(
        path: '/product/:slug',
        builder: (_, state) => ProductScreen(slug: state.pathParameters['slug']!),
      ),
      GoRoute(path: '/sign-in', builder: (_, _) => const SignInScreen()),
      GoRoute(path: '/checkout', builder: (_, _) => const CheckoutScreen()),
      GoRoute(
        path: '/orders/:id',
        builder: (_, state) => OrderScreen(
          id: state.pathParameters['id']!,
          payNow: state.uri.queryParameters['pay'] == '1',
        ),
      ),
      GoRoute(path: '/addresses', builder: (_, _) => const AddressesScreen()),
      GoRoute(path: '/addresses/new', builder: (_, _) => const AddressFormScreen()),
    ],
  );
});

class _Shell extends ConsumerWidget {
  const _Shell({required this.shell});

  final StatefulNavigationShell shell;

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final count = ref.watch(cartProvider).value?.itemCount ?? 0;
    return Scaffold(
      body: shell,
      bottomNavigationBar: NavigationBar(
        selectedIndex: shell.currentIndex,
        onDestinationSelected: (i) => shell.goBranch(i, initialLocation: i == shell.currentIndex),
        destinations: [
          const NavigationDestination(icon: Icon(LucideIcons.store), label: 'Shop'),
          NavigationDestination(
            icon: Badge(isLabelVisible: count > 0, label: Text('$count'), child: const Icon(LucideIcons.shoppingBag)),
            label: 'Cart',
          ),
          const NavigationDestination(icon: Icon(LucideIcons.package), label: 'Orders'),
          const NavigationDestination(icon: Icon(LucideIcons.user), label: 'Account'),
        ],
      ),
    );
  }
}
