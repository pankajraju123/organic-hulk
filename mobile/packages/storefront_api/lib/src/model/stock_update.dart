//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//

// ignore_for_file: unused_element
import 'package:copy_with_extension/copy_with_extension.dart';
import 'package:json_annotation/json_annotation.dart';

part 'stock_update.g.dart';


@CopyWith()
@JsonSerializable(
  checked: true,
  createToJson: true,
  disallowUnrecognizedKeys: false,
  explicitToJson: true,
)
class StockUpdate {
  /// Returns a new [StockUpdate] instance.
  StockUpdate({

    required  this.onHand,
  });

      /// Units physically in stock (must be ≥ reserved).
          // minimum: 0
          // maximum: 1000000
  @JsonKey(
    
    name: r'on_hand',
    required: true,
    includeIfNull: false,
  )


  final int onHand;





    @override
    bool operator ==(Object other) => identical(this, other) || other is StockUpdate &&
      other.onHand == onHand;

    @override
    int get hashCode =>
        onHand.hashCode;

  factory StockUpdate.fromJson(Map<String, dynamic> json) => _$StockUpdateFromJson(json);

  Map<String, dynamic> toJson() => _$StockUpdateToJson(this);

  @override
  String toString() {
    return toJson().toString();
  }

}

