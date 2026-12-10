//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//

// ignore_for_file: unused_element
import 'package:storefront_api/src/model/admin_order_summary.dart';
import 'package:copy_with_extension/copy_with_extension.dart';
import 'package:json_annotation/json_annotation.dart';

part 'admin_order_list.g.dart';


@CopyWith()
@JsonSerializable(
  checked: true,
  createToJson: true,
  disallowUnrecognizedKeys: false,
  explicitToJson: true,
)
class AdminOrderList {
  /// Returns a new [AdminOrderList] instance.
  AdminOrderList({

    required  this.data,

    required  this.nextCursor,
  });

  @JsonKey(
    
    name: r'data',
    required: true,
    includeIfNull: false,
  )


  final List<AdminOrderSummary> data;



  @JsonKey(
    
    name: r'next_cursor',
    required: true,
    includeIfNull: true,
  )


  final String? nextCursor;





    @override
    bool operator ==(Object other) => identical(this, other) || other is AdminOrderList &&
      other.data == data &&
      other.nextCursor == nextCursor;

    @override
    int get hashCode =>
        data.hashCode +
        (nextCursor == null ? 0 : nextCursor.hashCode);

  factory AdminOrderList.fromJson(Map<String, dynamic> json) => _$AdminOrderListFromJson(json);

  Map<String, dynamic> toJson() => _$AdminOrderListToJson(this);

  @override
  String toString() {
    return toJson().toString();
  }

}

