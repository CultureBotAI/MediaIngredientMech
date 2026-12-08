# Source-defined chemical classes

This draft extends the 8,818-owner MIM inventory with a native `CHEMICAL_CLASS` record type. It records the scope of a ChEBI class named by a Rhea chemical-input identifier. One permanent ID represents the class. An individual class member or a particular mixture would require its own identity evidence.

The first case is fatty acid methyl ester, CHEBI:4986. The original Rhea material input supplies this accession. KGM obtained the display name for this accession from an ontology lookup. ChEBI's definition and 177 subclasses support the class interpretation. The native record carries the material source, the class definition digest and the reviewed identity digest. Its chemical properties remain empty. The [source checksum catalog](review-authorities.json) identifies the reviewed inputs for each authorized native stage.
