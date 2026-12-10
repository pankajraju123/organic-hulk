//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//

// ignore_for_file: unused_element
import 'package:copy_with_extension/copy_with_extension.dart';
import 'package:json_annotation/json_annotation.dart';

part 'admin_variant_update.g.dart';


@CopyWith()
@JsonSerializable(
  checked: true,
  createToJson: true,
  disallowUnrecognizedKeys: false,
  explicitToJson: true,
)
class AdminVariantUpdate {
  /// Returns a new [AdminVariantUpdate] instance.
  AdminVariantUpdate({

     this.isActive,

     this.name,

     this.options,

     this.priceAmount,
  });

  @JsonKey(
    
    name: r'is_active',
    required: false,
    includeIfNull: false,
  )


  final bool? isActive;



  @JsonKey(
    
    name: r'name',
    required: false,
    includeIfNull: false,
  )


  final String? name;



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
    required: false,
    includeIfNull: false,
  )


  final int? priceAmount;





    @override
    bool operator ==(Object other) => identical(this, other) || other is AdminVariantUpdate &&
      other.isActive == isActive &&
      other.name == name &&
      other.options == options &&
      other.priceAmount == priceAmount;

    @override
    int get hashCode =>
        (isActive == null ? 0 : isActive.hashCode) +
        (name == null ? 0 : name.hashCode) +
        (options == null ? 0 : options.hashCode) +
        (priceAmount == null ? 0 : priceAmount.hashCode);

  factory AdminVariantUpdate.fromJson(Map<String, dynamic> json) => _$AdminVariantUpdateFromJson(json);

  Map<String, dynamic> toJson() => _$AdminVariantUpdateToJson(this);

  @override
  String toString() {
    return toJson().toString();
  }

}

