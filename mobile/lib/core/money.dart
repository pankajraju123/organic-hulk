import 'package:intl/intl.dart';

final _rupees = NumberFormat.decimalPattern('en_IN');

/// 49900 → "₹499", 49950 → "₹499.50", 12345600 → "₹1,23,456" (design-system §6). Never ".00".
String formatInr(int paise) {
  final sign = paise < 0 ? '-' : '';
  final abs = paise.abs();
  final rest = abs % 100;
  return '$sign₹${_rupees.format(abs ~/ 100)}${rest == 0 ? '' : '.${rest.toString().padLeft(2, '0')}'}';
}
