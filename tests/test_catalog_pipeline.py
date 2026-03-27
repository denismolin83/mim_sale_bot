from app.services.mim_catalog import parse_and_filter_catalog


def test_parse_and_filter_catalog_matches_sellout_with_rest_threshold() -> None:
    xml = """
    <CATALOG>
      <COMMODITIES NAME="TYRE" ID="1" VALUE="Шины">
        <COMMODITY>
          <NNOMMODIF>1001</NNOMMODIF>
          <SMODIFNAME>Тестовая позиция 3-х лет</SMODIFNAME>
          <SMNFCODE>A-01</SMNFCODE>
          <SSELLOUT>Да</SSELLOUT>
          <NREST>2</NREST>
          <NPRICE_PREPAYMENT>1000</NPRICE_PREPAYMENT>
        </COMMODITY>
        <COMMODITY>
          <NNOMMODIF>1001</NNOMMODIF>
          <SMODIFNAME>Тестовая позиция 3-х лет</SMODIFNAME>
          <SMNFCODE>A-01</SMNFCODE>
          <SSELLOUT>Нет</SSELLOUT>
          <NREST>3</NREST>
          <NPRICE_PREPAYMENT>900</NPRICE_PREPAYMENT>
        </COMMODITY>
      </COMMODITIES>
    </CATALOG>
    """.strip()

    result = parse_and_filter_catalog(xml.encode("utf-8"))
    assert result.processed_rows == 2
    assert len(result.aggregates) == 1
    item = result.aggregates[0]
    assert item.nncommodif == 1001
    assert item.total_rest == 5
    assert str(item.price_value) == "900"
    assert item.is_sellout is True
