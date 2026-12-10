//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//

// ignore_for_file: unused_element
import 'package:copy_with_extension/copy_with_extension.dart';
import 'package:json_annotation/json_annotation.dart';

part 'set_quantity.g.dart';


@CopyWith()
@JsonSerializable(
  checked: true,
  createToJson: true,
  disallowUnrecognizedKeys: false,
  explicitToJson: true,
)
class SetQuantity {
  /// Returns a new [SetQuantity] instance.
  SetQuantity({

    required  this.quantity,
  });

      /// Absolute quantity (not a delta).
          // minimum: 1
          // maximum: 10
  @JsonKey(
    
    name: r'quantity',
    required: true,
    includeIfNull: false,
  )


  final int quantity;





    @override
    bool operator ==(Object other) => identical(this, other) || other is SetQuantity &&
      other.quantity == quantity;

    @override
    int get hashCode =>
        quantity.hashCode;

  factory SetQuantity.fromJson(Map<String, dynamic> json) => _$SetQuantityFromJson(json);

  Map<String, dynamic> toJson() => _$SetQuantityToJson(this);

  @override
  String toString() {
    return toJson().toString();
  }

}

