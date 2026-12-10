import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:go_router/go_router.dart';
import 'package:lucide_icons_flutter/lucide_icons.dart';
import 'package:material_ui/material_ui.dart';

import '../../core/auth/auth_controller.dart';
import '../../core/config.dart';
import '../../core/theme/app_theme.dart';
import '../../core/theme/tokens.dart';

class AccountScreen extends ConsumerWidget {
  const AccountScreen({super.key});

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final user = ref.watch(authProvider).value;
    return Scaffold(
      appBar: AppBar(title: const Text('Account')),
      body: ListView(
        padding: const EdgeInsets.all(16),
        children: [
          if (user == null) ...[
            Text('Welcome', style: display(26)),
            const SizedBox(height: 8),
            const Text('Sign in to keep a cart and place orders.', style: TextStyle(color: Palette.inkSecondary)),
            const SizedBox(height: 16),
            FilledButton(onPressed: () => context.push('/sign-in'), child: const Text('Sign in')),
          ] else ...[
            Text('Hello', style: display(26)),
            Text(user.email ?? '', style: const TextStyle(color: Palette.inkSecondary)),
            const SizedBox(height: 16),
            OutlinedButton.icon(
              onPressed: () => ref.read(authProvider.notifier).signOut(),
              icon: const Icon(LucideIcons.logOut, size: 18),
              label: const Text('Sign out'),
            ),
          ],
          const SizedBox(height: 24),
          if (user != null) ...[
            ListTile(
              contentPadding: EdgeInsets.zero,
              leading: const Icon(LucideIcons.package),
              title: const Text('Orders'),
              trailing: const Icon(LucideIcons.chevronRight),
              onTap: () => context.go('/orders'),
            ),
            ListTile(
              contentPadding: EdgeInsets.zero,
              leading: const Icon(LucideIcons.mapPin),
              title: const Text('Addresses'),
              trailing: const Icon(LucideIcons.chevronRight),
              onTap: () => context.push('/addresses'),
            ),
            if (user.role.value == 'admin')
              const ListTile(
                contentPadding: EdgeInsets.zero,
                leading: Icon(LucideIcons.shieldCheck),
                title: Text('You are a store admin'),
                subtitle: Text('Manage products, stock and orders at /admin on the website.'),
              ),
          ],
          const Divider(),
          ListTile(
            contentPadding: EdgeInsets.zero,
            leading: const Icon(LucideIcons.server),
            title: const Text('API server'),
            subtitle: Text(AppConfig.apiBaseUrl),
          ),
        ],
      ),
    );
  }
}
