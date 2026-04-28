> **Legacy page** — This describes the database design used in Midvatten plugin **version 1.3.3 and earlier**.
> For the current database design, see [The database](https://github.com/henrikspa/qgis-midvatten-plugin/wiki/The-database).
> For the full legacy documentation index, see [v1.x Legacy Documentation](https://github.com/henrikspa/qgis-midvatten-plugin/wiki/Legacy-Documentation).

---

This is the database design that was used until Midvatten plugin version 1.3.3.
Some minor historical changes:
 - in table w\_qual\_lab from version 0.6.6 and 
 - in tables vlf\_data and seismic\_data from version 1.0.2.
 - in table w\_levels from version 1.1
Please note that the table meteo with related zz\_meteoparam was not
introduced until Midvatten plugin version 1.1
[![](https://github.com/henrikspa/qgis-midvatten-plugin/wiki/images/tabeller_relationer_v_1.1.0.png)](https://github.com/henrikspa/qgis-midvatten-plugin/wiki/images/tabeller_relationer_v_1.1.0.png)

Also see the [related information about the dictionaries](https://github.com/henrikspa/qgis-midvatten-plugin/wiki/8b.-Dictionaries-pre-v1.4) used before version 1.4. (Since plugin version 1.4 most of the dictionaries are included in the database zz_-tables.)

 - in table w\_qual\_field the column flow_lpm was replaced with column depth from version 1.4.
 - in version 1.4, some zz-tables ...
