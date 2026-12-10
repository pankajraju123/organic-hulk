//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//

// ignore_for_file: unused_element
import 'package:storefront_api/src/model/product_list_item.dart';
import 'package:copy_with_extension/copy_with_extension.dart';
import 'package:json_annotation/json_annotation.dart';

part 'related_products.g.dart';


@CopyWith()
@JsonSerializable(
  checked: true,
  createToJson: true,
  disallowUnrecognizedKeys: false,
  explicitToJson: true,
)
class RelatedProducts {
  /// Returns a new [RelatedProducts] instance.
  RelatedProducts({

    required  this.data,
  });

      /// Same category first, then featured.
  @JsonKey(
    
    name: r'data',
    required: true,
    includeIfNull: false,
  )


  final List<ProductListItem> data;





    @override
    bool operator ==(Object other) => identical(this, other) || other is RelatedProducts &&
      other.data == data;

    @override
    int get hashCode =>
        data.hashCode;

  factory RelatedProducts.fromJson(Map<String, dynamic> json) => _$RelatedProductsFromJson(json);

  Map<String, dynamic> toJson() => _$RelatedProductsToJson(this);

  @override
  String toString() {
    return toJson().toString();
  }

}

