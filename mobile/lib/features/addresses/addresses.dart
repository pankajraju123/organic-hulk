import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:go_router/go_router.dart';
import 'package:lucide_icons_flutter/lucide_icons.dart';
import 'package:material_ui/material_ui.dart';
import 'package:storefront_api/storefront_api.dart';

import '../../core/api/api_client.dart';
import '../../core/api/api_failure.dart';
import '../../core/auth/auth_controller.dart';
import '../../core/theme/app_theme.dart';
import '../../core/theme/tokens.dart';
import '../cart/add_to_cart.dart';

/// The signed-in user's saved addresses (default first). Empty when signed out.
final addressesProvider = FutureProvider<List<AddressOut>>((ref) async {
  if (await ref.watch(authProvider.future) == null) return const [];
  try {
    return (await ref.watch(apiProvider).getAddressesApi().listAddressesApiV1AddressesGet()).data!.data;
  } catch (e) {
    throw ApiFailure.from(e);
  }
});

final statesProvider = FutureProvider<List<StateOut>>((ref) async {
  try {
    return (await ref.watch(apiProvider).getAddressesApi().listStatesApiV1AddressesStatesGet()).data!.data;
  } catch (e) {
    throw ApiFailure.from(e);
  }
});

class AddressText extends StatelessWidget {
  const AddressText(this.a, {super.key});

  final AddressOut a;

  @override
  Widget build(BuildContext context) => Column(
    crossAxisAlignment: CrossAxisAlignment.start,
    children: [
      Text(a.fullName, style: const TextStyle(fontWeight: FontWeight.w600)),
      Text(
        [a.line1, a.line2, if (a.landmark != null) 'near ${a.landmark}'].whereType<String>().join(', '),
      ),
      Text('${a.city}, ${a.stateName} ${a.pincode}'),
      Text(a.phone, style: const TextStyle(color: Palette.inkSecondary)),
    ],
  );
}

/// Address book: make default, delete, add.
class AddressesScreen extends ConsumerWidget {
  const AddressesScreen({super.key});

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final addresses = ref.watch(addressesProvider);
    final api = ref.read(apiProvider).getAddressesApi();

    Future<void> act(Future<void> Function() fn) async {
      try {
        await fn();
      } catch (e) {
        if (context.mounted) showFailure(context, e);
      }
      ref.invalidate(addressesProvider);
    }

    return Scaffold(
      appBar: AppBar(title: const Text('Addresses')),
      floatingActionButton: FloatingActionButton.extended(
        onPressed: () async {
          await context.push<AddressOut>('/addresses/new');
          ref.invalidate(addressesProvider);
        },
        icon: const Icon(LucideIcons.plus),
        label: const Text('Add address'),
      ),
      body: addresses.when(
        loading: () => const Center(child: CircularProgressIndicator()),
        error: (e, _) => Center(child: Text(ApiFailure.from(e).message)),
        data: (list) => list.isEmpty
            ? const Center(child: Text('No saved addresses yet.'))
            : ListView.separated(
                padding: const EdgeInsets.fromLTRB(16, 16, 16, 96),
                itemCount: list.length,
                separatorBuilder: (_, _) => const SizedBox(height: 12),
                itemBuilder: (_, i) {
                  final a = list[i];
                  return Container(
                    padding: const EdgeInsets.all(16),
                    decoration: BoxDecoration(
                      color: Palette.surface,
                      border: Border.all(color: Palette.line),
                      borderRadius: const BorderRadius.all(Radii.xxl),
                    ),
                    child: Column(
                      crossAxisAlignment: CrossAxisAlignment.start,
                      children: [
                        Row(
                          crossAxisAlignment: CrossAxisAlignment.start,
                          children: [
                            Expanded(child: AddressText(a)),
                            if (a.isDefault)
                              Chip(
                                label: const Text('Default'),
                                backgroundColor: Tone.info.bg,
                                side: BorderSide(color: Tone.info.border),
                                labelStyle: TextStyle(color: Tone.info.fg, fontSize: 12),
                              ),
                          ],
                        ),
                        Row(
                          children: [
                            if (!a.isDefault)
                              TextButton(
                                onPressed: () => act(() => api.setDefaultApiV1AddressesAddressIdDefaultPost(addressId: a.id)),
                                child: const Text('Make default'),
                              ),
                            const Spacer(),
                            TextButton.icon(
                              style: TextButton.styleFrom(foregroundColor: Tone.error.fg),
                              onPressed: () async {
                                final ok = await showDialog<bool>(
                                  context: context,
                                  builder: (c) => AlertDialog(
                                    title: const Text('Delete this address?'),
                                    actions: [
                                      TextButton(onPressed: () => c.pop(false), child: const Text('Keep')),
                                      TextButton(onPressed: () => c.pop(true), child: const Text('Delete')),
                                    ],
                                  ),
                                );
                                if (ok == true) {
                                  await act(() => api.deleteAddressApiV1AddressesAddressIdDelete(addressId: a.id));
                                }
                              },
                              icon: const Icon(LucideIcons.trash2, size: 16),
                              label: const Text('Delete'),
                            ),
                          ],
                        ),
                      ],
                    ),
                  );
                },
              ),
      ),
    );
  }
}

/// New address form; pops with the created [AddressOut].
class AddressFormScreen extends ConsumerStatefulWidget {
  const AddressFormScreen({super.key});

  @override
  ConsumerState<AddressFormScreen> createState() => _AddressFormScreenState();
}

class _AddressFormScreenState extends ConsumerState<AddressFormScreen> {
  final _form = GlobalKey<FormState>();
  final _c = {
    for (final k in ['full_name', 'phone', 'line1', 'line2', 'landmark', 'city', 'pincode']) k: TextEditingController(),
  };
  String? _state;
  bool _default = false;
  bool _busy = false;
  Map<String, String> _fieldErrors = {};
  String? _error;

  @override
  void dispose() {
    for (final c in _c.values) {
      c.dispose();
    }
    super.dispose();
  }

  Future<void> _save() async {
    if (!_form.currentState!.validate()) return;
    setState(() {
      _busy = true;
      _error = null;
      _fieldErrors = {};
    });
    String? opt(String k) => _c[k]!.text.trim().isEmpty ? null : _c[k]!.text.trim();
    try {
      final res = await ref.read(apiProvider).getAddressesApi().createAddressApiV1AddressesPost(
        addressCreate: AddressCreate(
          fullName: _c['full_name']!.text,
          phone: _c['phone']!.text,
          line1: _c['line1']!.text,
          line2: opt('line2'),
          landmark: opt('landmark'),
          city: _c['city']!.text,
          stateCode: AddressCreateStateCodeEnum.values.firstWhere((e) => e.value == _state),
          pincode: _c['pincode']!.text.trim(),
          isDefault: _default,
        ),
      );
      ref.invalidate(addressesProvider);
      if (mounted) context.pop(res.data);
    } catch (e) {
      final f = ApiFailure.from(e);
      setState(() {
        _error = f.code == 'validation_error' ? 'Please check the highlighted fields.' : f.message;
        _fieldErrors = {
          for (final d in f.details)
            if (d is Map && d['field'] is String) d['field'] as String: '${(d['meta'] as Map?)?['message'] ?? d['issue']}',
        };
      });
    } finally {
      if (mounted) setState(() => _busy = false);
    }
  }

  Widget _field(String key, String label, {bool required = true, TextInputType? keyboard, int? maxLength}) => Padding(
    padding: const EdgeInsets.only(bottom: 12),
    child: TextFormField(
      controller: _c[key],
      keyboardType: keyboard,
      maxLength: maxLength,
      decoration: InputDecoration(labelText: label, errorText: _fieldErrors[key], counterText: ''),
      validator: required ? (v) => (v == null || v.trim().isEmpty) ? 'Required' : null : null,
    ),
  );

  @override
  Widget build(BuildContext context) {
    final states = ref.watch(statesProvider);
    return Scaffold(
      appBar: AppBar(title: const Text('New address')),
      body: Form(
        key: _form,
        child: ListView(
          padding: const EdgeInsets.all(16),
          children: [
            _field('full_name', 'Full name', maxLength: 100),
            _field('phone', 'Mobile number (for the courier)', keyboard: TextInputType.phone),
            _field('line1', 'House / flat / building', maxLength: 200),
            _field('line2', 'Street / area (optional)', required: false, maxLength: 200),
            _field('landmark', 'Landmark (optional)', required: false, maxLength: 120),
            _field('city', 'City / town', maxLength: 100),
            Padding(
              padding: const EdgeInsets.only(bottom: 12),
              child: DropdownButtonFormField<String>(
                initialValue: _state,
                isExpanded: true,
                decoration: InputDecoration(labelText: 'State / UT', errorText: _fieldErrors['state_code']),
                items: [
                  for (final s in states.value ?? const <StateOut>[])
                    DropdownMenuItem(value: s.code, child: Text(s.name)),
                ],
                onChanged: (v) => setState(() => _state = v),
                validator: (v) => v == null ? 'Required' : null,
              ),
            ),
            _field('pincode', 'PIN code', keyboard: TextInputType.number, maxLength: 6),
            CheckboxListTile(
              contentPadding: EdgeInsets.zero,
              value: _default,
              onChanged: (v) => setState(() => _default = v ?? false),
              title: const Text('Make this my default address'),
              controlAffinity: ListTileControlAffinity.leading,
            ),
            if (_error != null)
              Padding(padding: const EdgeInsets.only(bottom: 12), child: Text(_error!, style: TextStyle(color: Tone.error.fg))),
            FilledButton(onPressed: _busy ? null : _save, child: Text(_busy ? 'Saving…' : 'Save address')),
            const SizedBox(height: 8),
            Text('Delivery is available across India.', textAlign: TextAlign.center, style: TextStyle(color: Palette.inkSecondary, fontFeatures: tabular)),
          ],
        ),
      ),
    );
  }
}
