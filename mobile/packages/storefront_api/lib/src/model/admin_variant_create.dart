//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//

// ignore_for_file: unused_element
import 'package:copy_with_extension/copy_with_extension.dart';
import 'package:json_annotation/json_annotation.dart';

part 'admin_variant_create.g.dart';


@CopyWith()
@JsonSerializable(
  checked: true,
  createToJson: true,
  disallowUnrecognizedKeys: false,
  explicitToJson: true,
)
class AdminVariantCreate {
  /// Returns a new [AdminVariantCreate] instance.
  AdminVariantCreate({

     this.isActive = true,

    required  this.name,

     this.onHand = 0,

     this.options,

    required  this.priceAmount,

    required  this.sku,
  });

  @JsonKey(
    defaultValue: true,
    name: r'is_active',
    required: false,
    includeIfNull: false,
  )


  final bool? isActive;



  @JsonKey(
    
    name: r'name',
    required: true,
    includeIfNull: false,
  )


  final String name;



          // minimum: 0
          // maximum: 1000000
  @JsonKey(
    defaultValue: 0,
    name: r'on_hand',
    required: false,
    includeIfNull: false,
  )


  final int? onHand;



  @JsonKey(
    
    name: r'options',
    required: false,
    includeIfNull: false,
  )


  final Map<String, String>? options;



      /// Paise.
          // minimum: 0
          // maximum: 1000000000
  @JsonKey(
    
    name: r'price_amount',
    required: true,
    includeIfNull: false,
  )


  final int priceAmount;



      /// Uppercase letters, digits, . _ -
  @JsonKey(
    
    name: r'sku',
    required: true,
    includeIfNull: false,
  )


  final String sku;





    @override
    bool operator ==(Object other) => identical(this, other) || other is AdminVariantCreate &&
      other.isActive == isActive &&
      other.name == name &&
      other.onHand == onHand &&
      other.options == options &&
      other.priceAmount == priceAmount &&
      other.sku == sku;

    @override
    int get hashCode =>
        isActive.hashCode +
        name.hashCode +
        onHand.hashCode +
        (options == null ? 0 : options.hashCode) +
        priceAmount.hashCode +
        sku.hashCode;

  factory AdminVariantCreate.fromJson(Map<String, dynamic> json) => _$AdminVariantCreateFromJson(json);

  Map<String, dynamic> toJson() => _$AdminVariantCreateToJson(this);

  @override
  String toString() {
    return toJson().toString();
  }

}

