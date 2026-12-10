import 'package:storefront_api/src/model/address_create.dart';
import 'package:storefront_api/src/model/address_list.dart';
import 'package:storefront_api/src/model/address_out.dart';
import 'package:storefront_api/src/model/address_update.dart';
import 'package:storefront_api/src/model/admin_customer.dart';
import 'package:storefront_api/src/model/admin_order.dart';
import 'package:storefront_api/src/model/admin_order_action_in.dart';
import 'package:storefront_api/src/model/admin_order_list.dart';
import 'package:storefront_api/src/model/admin_order_summary.dart';
import 'package:storefront_api/src/model/admin_product.dart';
import 'package:storefront_api/src/model/admin_product_create.dart';
import 'package:storefront_api/src/model/admin_product_list.dart';
import 'package:storefront_api/src/model/admin_product_summary.dart';
import 'package:storefront_api/src/model/admin_product_update.dart';
import 'package:storefront_api/src/model/admin_variant.dart';
import 'package:storefront_api/src/model/admin_variant_create.dart';
import 'package:storefront_api/src/model/admin_variant_update.dart';
import 'package:storefront_api/src/model/cart_item_out.dart';
import 'package:storefront_api/src/model/cart_out.dart';
import 'package:storefront_api/src/model/cart_summary.dart';
import 'package:storefront_api/src/model/category_list.dart';
import 'package:storefront_api/src/model/category_out.dart';
import 'package:storefront_api/src/model/category_ref.dart';
import 'package:storefront_api/src/model/default_variant.dart';
import 'package:storefront_api/src/model/email_otp_request.dart';
import 'package:storefront_api/src/model/email_otp_verify.dart';
import 'package:storefront_api/src/model/error_body.dart';
import 'package:storefront_api/src/model/error_detail.dart';
import 'package:storefront_api/src/model/error_response.dart';
import 'package:storefront_api/src/model/gst_breakdown.dart';
import 'package:storefront_api/src/model/gst_slab.dart';
import 'package:storefront_api/src/model/health_checks.dart';
import 'package:storefront_api/src/model/health_response.dart';
import 'package:storefront_api/src/model/money.dart';
import 'package:storefront_api/src/model/order_gst.dart';
import 'package:storefront_api/src/model/order_item_out.dart';
import 'package:storefront_api/src/model/order_list.dart';
import 'package:storefront_api/src/model/order_out.dart';
import 'package:storefront_api/src/model/order_summary_out.dart';
import 'package:storefront_api/src/model/otp_requested.dart';
import 'package:storefront_api/src/model/payment_session_out.dart';
import 'package:storefront_api/src/model/payment_summary_out.dart';
import 'package:storefront_api/src/model/place_order.dart';
import 'package:storefront_api/src/model/product_detail.dart';
import 'package:storefront_api/src/model/product_gst.dart';
import 'package:storefront_api/src/model/product_image_out.dart';
import 'package:storefront_api/src/model/product_list.dart';
import 'package:storefront_api/src/model/product_list_item.dart';
import 'package:storefront_api/src/model/product_spec.dart';
import 'package:storefront_api/src/model/refresh_request.dart';
import 'package:storefront_api/src/model/related_products.dart';
import 'package:storefront_api/src/model/set_quantity.dart';
import 'package:storefront_api/src/model/shipping_address_out.dart';
import 'package:storefront_api/src/model/sign_in_response.dart';
import 'package:storefront_api/src/model/spec_in.dart';
import 'package:storefront_api/src/model/state_list.dart';
import 'package:storefront_api/src/model/state_out.dart';
import 'package:storefront_api/src/model/stock_update.dart';
import 'package:storefront_api/src/model/token_pair.dart';
import 'package:storefront_api/src/model/user_profile.dart';
import 'package:storefront_api/src/model/variant_detail.dart';
import 'package:storefront_api/src/model/webhook_ack.dart';

final _regList = RegExp(r'^List<(.*)>$');
final _regSet = RegExp(r'^Set<(.*)>$');
final _regMap = RegExp(r'^Map<String,(.*)>$');

  ReturnType deserialize<ReturnType, BaseType>(dynamic value, String targetType, {bool growable= true}) {
      switch (targetType) {
        case 'String':
          return '$value' as ReturnType;
        case 'int':
          return (value is int ? value : int.parse('$value')) as ReturnType;
        case 'bool':
          if (value is bool) {
            return value as ReturnType;
          }
          final valueString = '$value'.toLowerCase();
          return (valueString == 'true' || valueString == '1') as ReturnType;
        case 'double':
          return (value is double ? value : double.parse('$value')) as ReturnType;
        case 'AddressCreate':
          return AddressCreate.fromJson(value as Map<String, dynamic>) as ReturnType;
        case 'AddressList':
          return AddressList.fromJson(value as Map<String, dynamic>) as ReturnType;
        case 'AddressOut':
          return AddressOut.fromJson(value as Map<String, dynamic>) as ReturnType;
        case 'AddressUpdate':
          return AddressUpdate.fromJson(value as Map<String, dynamic>) as ReturnType;
        case 'AdminCustomer':
          return AdminCustomer.fromJson(value as Map<String, dynamic>) as ReturnType;
        case 'AdminOrder':
          return AdminOrder.fromJson(value as Map<String, dynamic>) as ReturnType;
        case 'AdminOrderActionIn':
          return AdminOrderActionIn.fromJson(value as Map<String, dynamic>) as ReturnType;
        case 'AdminOrderList':
          return AdminOrderList.fromJson(value as Map<String, dynamic>) as ReturnType;
        case 'AdminOrderSummary':
          return AdminOrderSummary.fromJson(value as Map<String, dynamic>) as ReturnType;
        case 'AdminProduct':
          return AdminProduct.fromJson(value as Map<String, dynamic>) as ReturnType;
        case 'AdminProductCreate':
          return AdminProductCreate.fromJson(value as Map<String, dynamic>) as ReturnType;
        case 'AdminProductList':
          return AdminProductList.fromJson(value as Map<String, dynamic>) as ReturnType;
        case 'AdminProductSummary':
          return AdminProductSummary.fromJson(value as Map<String, dynamic>) as ReturnType;
        case 'AdminProductUpdate':
          return AdminProductUpdate.fromJson(value as Map<String, dynamic>) as ReturnType;
        case 'AdminVariant':
          return AdminVariant.fromJson(value as Map<String, dynamic>) as ReturnType;
        case 'AdminVariantCreate':
          return AdminVariantCreate.fromJson(value as Map<String, dynamic>) as ReturnType;
        case 'AdminVariantUpdate':
          return AdminVariantUpdate.fromJson(value as Map<String, dynamic>) as ReturnType;
        case 'CartItemOut':
          return CartItemOut.fromJson(value as Map<String, dynamic>) as ReturnType;
        case 'CartOut':
          return CartOut.fromJson(value as Map<String, dynamic>) as ReturnType;
        case 'CartSummary':
          return CartSummary.fromJson(value as Map<String, dynamic>) as ReturnType;
        case 'CategoryList':
          return CategoryList.fromJson(value as Map<String, dynamic>) as ReturnType;
        case 'CategoryOut':
          return CategoryOut.fromJson(value as Map<String, dynamic>) as ReturnType;
        case 'CategoryRef':
          return CategoryRef.fromJson(value as Map<String, dynamic>) as ReturnType;
        case 'DefaultVariant':
          return DefaultVariant.fromJson(value as Map<String, dynamic>) as ReturnType;
        case 'EmailOtpRequest':
          return EmailOtpRequest.fromJson(value as Map<String, dynamic>) as ReturnType;
        case 'EmailOtpVerify':
          return EmailOtpVerify.fromJson(value as Map<String, dynamic>) as ReturnType;
        case 'ErrorBody':
          return ErrorBody.fromJson(value as Map<String, dynamic>) as ReturnType;
        case 'ErrorDetail':
          return ErrorDetail.fromJson(value as Map<String, dynamic>) as ReturnType;
        case 'ErrorResponse':
          return ErrorResponse.fromJson(value as Map<String, dynamic>) as ReturnType;
        case 'GstBreakdown':
          return GstBreakdown.fromJson(value as Map<String, dynamic>) as ReturnType;
        case 'GstSlab':
          return GstSlab.fromJson(value as Map<String, dynamic>) as ReturnType;
        case 'HealthChecks':
          return HealthChecks.fromJson(value as Map<String, dynamic>) as ReturnType;
        case 'HealthResponse':
          return HealthResponse.fromJson(value as Map<String, dynamic>) as ReturnType;
        case 'Money':
          return Money.fromJson(value as Map<String, dynamic>) as ReturnType;
        case 'OrderGst':
          return OrderGst.fromJson(value as Map<String, dynamic>) as ReturnType;
        case 'OrderItemOut':
          return OrderItemOut.fromJson(value as Map<String, dynamic>) as ReturnType;
        case 'OrderList':
          return OrderList.fromJson(value as Map<String, dynamic>) as ReturnType;
        case 'OrderOut':
          return OrderOut.fromJson(value as Map<String, dynamic>) as ReturnType;
        case 'OrderSummaryOut':
          return OrderSummaryOut.fromJson(value as Map<String, dynamic>) as ReturnType;
        case 'OtpRequested':
          return OtpRequested.fromJson(value as Map<String, dynamic>) as ReturnType;
        case 'PaymentSessionOut':
          return PaymentSessionOut.fromJson(value as Map<String, dynamic>) as ReturnType;
        case 'PaymentSummaryOut':
          return PaymentSummaryOut.fromJson(value as Map<String, dynamic>) as ReturnType;
        case 'PlaceOrder':
          return PlaceOrder.fromJson(value as Map<String, dynamic>) as ReturnType;
        case 'ProductDetail':
          return ProductDetail.fromJson(value as Map<String, dynamic>) as ReturnType;
        case 'ProductGst':
          return ProductGst.fromJson(value as Map<String, dynamic>) as ReturnType;
        case 'ProductImageOut':
          return ProductImageOut.fromJson(value as Map<String, dynamic>) as ReturnType;
        case 'ProductList':
          return ProductList.fromJson(value as Map<String, dynamic>) as ReturnType;
        case 'ProductListItem':
          return ProductListItem.fromJson(value as Map<String, dynamic>) as ReturnType;
        case 'ProductSpec':
          return ProductSpec.fromJson(value as Map<String, dynamic>) as ReturnType;
        case 'RefreshRequest':
          return RefreshRequest.fromJson(value as Map<String, dynamic>) as ReturnType;
        case 'RelatedProducts':
          return RelatedProducts.fromJson(value as Map<String, dynamic>) as ReturnType;
        case 'SetQuantity':
          return SetQuantity.fromJson(value as Map<String, dynamic>) as ReturnType;
        case 'ShippingAddressOut':
          return ShippingAddressOut.fromJson(value as Map<String, dynamic>) as ReturnType;
        case 'SignInResponse':
          return SignInResponse.fromJson(value as Map<String, dynamic>) as ReturnType;
        case 'SpecIn':
          return SpecIn.fromJson(value as Map<String, dynamic>) as ReturnType;
        case 'StateList':
          return StateList.fromJson(value as Map<String, dynamic>) as ReturnType;
        case 'StateOut':
          return StateOut.fromJson(value as Map<String, dynamic>) as ReturnType;
        case 'StockUpdate':
          return StockUpdate.fromJson(value as Map<String, dynamic>) as ReturnType;
        case 'TokenPair':
          return TokenPair.fromJson(value as Map<String, dynamic>) as ReturnType;
        case 'UserProfile':
          return UserProfile.fromJson(value as Map<String, dynamic>) as ReturnType;
        case 'VariantDetail':
          return VariantDetail.fromJson(value as Map<String, dynamic>) as ReturnType;
        case 'WebhookAck':
          return WebhookAck.fromJson(value as Map<String, dynamic>) as ReturnType;
        default:
          RegExpMatch? match;

          if (value is List && (match = _regList.firstMatch(targetType)) != null) {
            targetType = match![1]!; // ignore: parameter_assignments
            return value
              .map<BaseType>((dynamic v) => deserialize<BaseType, BaseType>(v, targetType, growable: growable))
              .toList(growable: growable) as ReturnType;
          }
          if (value is Set && (match = _regSet.firstMatch(targetType)) != null) {
            targetType = match![1]!; // ignore: parameter_assignments
            return value
              .map<BaseType>((dynamic v) => deserialize<BaseType, BaseType>(v, targetType, growable: growable))
              .toSet() as ReturnType;
          }
          if (value is Map && (match = _regMap.firstMatch(targetType)) != null) {
            targetType = match![1]!.trim(); // ignore: parameter_assignments
            return Map<String, BaseType>.fromIterables(
              value.keys as Iterable<String>,
              value.values.map((dynamic v) => deserialize<BaseType, BaseType>(v, targetType, growable: growable)),
            ) as ReturnType;
          }
          break;
    }
    throw Exception('Cannot deserialize');
  }