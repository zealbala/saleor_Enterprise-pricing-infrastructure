import graphene
from prices import Money

from ...plugins.const import APP_ID_PREFIX
from ...tests.utils import dummy_editorjs
from ..interface import ShippingMethodData
from ..utils import (
    convert_checkout_delivery_to_shipping_method_data,
    convert_shipping_method_data_to_checkout_delivery,
)


def test_checkout_delivery_keeps_rich_text_description_of_built_in_method(
    checkout,
):
    # given
    description = dummy_editorjs("Delivered anywhere in Canada.")
    shipping_method_data = ShippingMethodData(
        id="1",
        name="Courier",
        description=description,
        price=Money(10, "USD"),
    )

    # when
    checkout_delivery = convert_shipping_method_data_to_checkout_delivery(
        shipping_method_data, checkout
    )
    checkout_delivery.save()
    checkout_delivery.refresh_from_db()
    result = convert_checkout_delivery_to_shipping_method_data(checkout_delivery)

    # then
    assert result.description == description


def test_checkout_delivery_keeps_plain_text_description_of_external_method(
    checkout,
):
    # given
    description = "Delivered by the carrier's app."
    shipping_method_data = ShippingMethodData(
        id=graphene.Node.to_global_id(APP_ID_PREFIX, "1:express"),
        name="Express",
        description=description,
        price=Money(10, "USD"),
    )

    # when
    checkout_delivery = convert_shipping_method_data_to_checkout_delivery(
        shipping_method_data, checkout
    )
    checkout_delivery.save()
    checkout_delivery.refresh_from_db()
    result = convert_checkout_delivery_to_shipping_method_data(checkout_delivery)

    # then
    assert checkout_delivery.description == description
    assert result.description == description


def test_checkout_delivery_reads_description_cached_as_python_repr(
    checkout, checkout_delivery, shipping_zone
):
    # given
    description = dummy_editorjs("Delivered anywhere in Canada.")
    delivery = checkout_delivery(checkout)
    delivery.description = str(description)
    delivery.save(update_fields=["description"])

    # when
    result = convert_checkout_delivery_to_shipping_method_data(delivery)

    # then
    assert result.description == description


def test_checkout_delivery_with_unreadable_description_returns_none(
    checkout, checkout_delivery, shipping_zone
):
    # given
    delivery = checkout_delivery(checkout)
    delivery.description = "{'blocks': [__import__('os')]}"
    delivery.save(update_fields=["description"])

    # when
    result = convert_checkout_delivery_to_shipping_method_data(delivery)

    # then
    assert result.description is None
