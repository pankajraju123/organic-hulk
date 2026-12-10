//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//

// ignore_for_file: unused_element
import 'package:storefront_api/src/model/state_out.dart';
import 'package:copy_with_extension/copy_with_extension.dart';
import 'package:json_annotation/json_annotation.dart';

part 'state_list.g.dart';


@CopyWith()
@JsonSerializable(
  checked: true,
  createToJson: true,
  disallowUnrecognizedKeys: false,
  explicitToJson: true,
)
class StateList {
  /// Returns a new [StateList] instance.
  StateList({

    required  this.data,
  });

  @JsonKey(
    
    name: r'data',
    required: true,
    includeIfNull: false,
  )


  final List<StateOut> data;





    @override
    bool operator ==(Object other) => identical(this, other) || other is StateList &&
      other.data == data;

    @override
    int get hashCode =>
        data.hashCode;

  factory StateList.fromJson(Map<String, dynamic> json) => _$StateListFromJson(json);

  Map<String, dynamic> toJson() => _$StateListToJson(this);

  @override
  String toString() {
    return toJson().toString();
  }

}

