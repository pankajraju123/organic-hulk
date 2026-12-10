//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//

// ignore_for_file: unused_element
import 'package:storefront_api/src/model/product_list_item.dart';
import 'package:copy_with_extension/copy_with_extension.dart';
import 'package:json_annotation/json_annotation.dart';

part 'product_list.g.dart';


@CopyWith()
@JsonSerializable(
  checked: true,
  createToJson: true,
  disallowUnrecognizedKeys: false,
  explicitToJson: true,
)
class ProductList {
  /// Returns a new [ProductList] instance.
  ProductList({

    required  this.data,

    required  this.nextCursor,
  });

  @JsonKey(
    
    name: r'data',
    required: true,
    includeIfNull: false,
  )


  final List<ProductListItem> data;



      /// Pass as `cursor` for the next page; null at end.
  @JsonKey(
    
    name: r'next_cursor',
    required: true,
    includeIfNull: true,
  )


  final String? nextCursor;





    @override
    bool operator ==(Object other) => identical(this, other) || other is ProductList &&
      other.data == data &&
      other.nextCursor == nextCursor;

    @override
    int get hashCode =>
        data.hashCode +
        (nextCursor == null ? 0 : nextCursor.hashCode);

  factory ProductList.fromJson(Map<String, dynamic> json) => _$ProductListFromJson(json);

  Map<String, dynamic> toJson() => _$ProductListToJson(this);

  @override
  String toString() {
    return toJson().toString();
  }

}

