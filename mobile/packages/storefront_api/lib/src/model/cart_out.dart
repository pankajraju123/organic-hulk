//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//

// ignore_for_file: unused_element
import 'package:storefront_api/src/model/cart_summary.dart';
import 'package:storefront_api/src/model/cart_item_out.dart';
import 'package:copy_with_extension/copy_with_extension.dart';
import 'package:json_annotation/json_annotation.dart';

part 'cart_out.g.dart';


@CopyWith()
@JsonSerializable(
  checked: true,
  createToJson: true,
  disallowUnrecognizedKeys: false,
  explicitToJson: true,
)
class CartOut {
  /// Returns a new [CartOut] instance.
  CartOut({

    required  this.canCheckout,

    required  this.delivery,

    required  this.itemCount,

    required  this.items,

    required  this.maxQuantityPerItem,

    required  this.summary,
  });

      /// True when there are items and every line is `ok`.
  @JsonKey(
    
    name: r'can_checkout',
    required: true,
    includeIfNull: false,
  )


  final bool canCheckout;



  @JsonKey(
    
    name: r'delivery',
    required: true,
    includeIfNull: false,
  )


  final CartOutDeliveryEnum delivery;



      /// Sum of quantities across all lines.
  @JsonKey(
    
    name: r'item_count',
    required: true,
    includeIfNull: false,
  )


  final int itemCount;



  @JsonKey(
    
    name: r'items',
    required: true,
    includeIfNull: false,
  )


  final List<CartItemOut> items;



  @JsonKey(
    
    name: r'max_quantity_per_item',
    required: true,
    includeIfNull: false,
  )


  final int maxQuantityPerItem;



  @JsonKey(
    
    name: r'summary',
    required: true,
    includeIfNull: false,
  )


  final CartSummary summary;





    @override
    bool operator ==(Object other) => identical(this, other) || other is CartOut &&
      other.canCheckout == canCheckout &&
      other.delivery == delivery &&
      other.itemCount == itemCount &&
      other.items == items &&
      other.maxQuantityPerItem == maxQuantityPerItem &&
      other.summary == summary;

    @override
    int get hashCode =>
        canCheckout.hashCode +
        delivery.hashCode +
        itemCount.hashCode +
        items.hashCode +
        maxQuantityPerItem.hashCode +
        summary.hashCode;

  factory CartOut.fromJson(Map<String, dynamic> json) => _$CartOutFromJson(json);

  Map<String, dynamic> toJson() => _$CartOutToJson(this);

  @override
  String toString() {
    return toJson().toString();
  }

}

enum CartOutDeliveryEnum {
@JsonValue(r'free')
free(r'free'),
@JsonValue(r'charged')
charged(r'charged'),
@JsonValue(r'none')
none(r'none');

const CartOutDeliveryEnum(this.value);

final String value;

@override
String toString() => value;
}


