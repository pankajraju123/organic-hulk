//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//

// ignore_for_file: unused_element
import 'package:storefront_api/src/model/admin_product_summary.dart';
import 'package:copy_with_extension/copy_with_extension.dart';
import 'package:json_annotation/json_annotation.dart';

part 'admin_product_list.g.dart';


@CopyWith()
@JsonSerializable(
  checked: true,
  createToJson: true,
  disallowUnrecognizedKeys: false,
  explicitToJson: true,
)
class AdminProductList {
  /// Returns a new [AdminProductList] instance.
  AdminProductList({

    required  this.data,

    required  this.nextCursor,
  });

  @JsonKey(
    
    name: r'data',
    required: true,
    includeIfNull: false,
  )


  final List<AdminProductSummary> data;



  @JsonKey(
    
    name: r'next_cursor',
    required: true,
    includeIfNull: true,
  )


  final String? nextCursor;





    @override
    bool operator ==(Object other) => identical(this, other) || other is AdminProductList &&
      other.data == data &&
      other.nextCursor == nextCursor;

    @override
    int get hashCode =>
        data.hashCode +
        (nextCursor == null ? 0 : nextCursor.hashCode);

  factory AdminProductList.fromJson(Map<String, dynamic> json) => _$AdminProductListFromJson(json);

  Map<String, dynamic> toJson() => _$AdminProductListToJson(this);

  @override
  String toString() {
    return toJson().toString();
  }

}

