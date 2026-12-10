import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:go_router/go_router.dart';
import 'package:material_ui/material_ui.dart';

import '../../core/api/api_failure.dart';
import '../../core/auth/auth_controller.dart';
import '../../core/theme/app_theme.dart';
import '../../core/theme/tokens.dart';

/// Email OTP sign-in: email → 6-digit code (SOT §4 "Auth"). No passwords.
class SignInScreen extends ConsumerStatefulWidget {
  const SignInScreen({super.key});

  @override
  ConsumerState<SignInScreen> createState() => _SignInScreenState();
}

class _SignInScreenState extends ConsumerState<SignInScreen> {
  final _email = TextEditingController();
  final _code = TextEditingController();
  bool _codeSent = false;
  bool _busy = false;
  String? _error;

  @override
  void dispose() {
    _email.dispose();
    _code.dispose();
    super.dispose();
  }

  Future<void> _run(Future<void> Function() action) async {
    setState(() {
      _busy = true;
      _error = null;
    });
    try {
      await action();
    } on ApiFailure catch (f) {
      setState(() {
        _error = switch (f.code) {
          'otp_invalid' => 'Wrong code. ${f.firstMeta['attempts_remaining'] ?? ''} attempt(s) left.',
          'otp_rate_limited' => 'Please wait ${f.firstMeta['retry_after_seconds'] ?? 30} s before asking again.',
          _ => f.message,
        };
      });
    } finally {
      if (mounted) setState(() => _busy = false);
    }
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(),
      body: ListView(
        padding: const EdgeInsets.all(24),
        children: [
          Text('Sign in', style: display(32)),
          const SizedBox(height: 8),
          const Text(
            'No password needed: we email you a one-time code. New here? This creates your account.',
            style: TextStyle(color: Palette.inkSecondary),
          ),
          const SizedBox(height: 24),
          TextField(
            controller: _email,
            enabled: !_codeSent,
            keyboardType: TextInputType.emailAddress,
            autofillHints: const [AutofillHints.email],
            decoration: const InputDecoration(labelText: 'Email'),
          ),
          if (_codeSent) ...[
            const SizedBox(height: 16),
            TextField(
              controller: _code,
              keyboardType: TextInputType.number,
              maxLength: 6,
              autofillHints: const [AutofillHints.oneTimeCode],
              style: const TextStyle(letterSpacing: 6, fontSize: 20, fontFeatures: tabular),
              decoration: const InputDecoration(labelText: '6-digit code', counterText: ''),
            ),
          ],
          if (_error != null) ...[
            const SizedBox(height: 12),
            Text(_error!, style: TextStyle(color: Tone.error.fg)),
          ],
          const SizedBox(height: 20),
          FilledButton(
            onPressed: _busy
                ? null
                : () => _run(() async {
                    final auth = ref.read(authProvider.notifier);
                    if (!_codeSent) {
                      await auth.requestCode(_email.text.trim());
                      setState(() => _codeSent = true);
                    } else {
                      await auth.verifyCode(_email.text.trim(), _code.text.trim());
                      if (context.mounted) context.pop();
                    }
                  }),
            child: Text(_busy ? 'Please wait…' : (_codeSent ? 'Sign in' : 'Send code')),
          ),
          if (_codeSent)
            TextButton(
              onPressed: _busy ? null : () => setState(() => _codeSent = false),
              child: const Text('Use a different email'),
            ),
        ],
      ),
    );
  }
}
