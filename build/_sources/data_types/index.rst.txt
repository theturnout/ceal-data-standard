Data Types
-----------

.. contents::
   :local:




boolean
^^^^^^^

A ``boolean`` represents a true or false value. Possible values are ``true`` or 
``false``.

date
^^^^

All dates must conform to the `ISO 8601`_ standard on dates. The
format model of such a date is ``YYYY-MM-DD``. 


positive decimal
^^^^^^^^^^^^^^^^
A ``positive decimal`` is a number that may contain a fractional part
and is non-negative.


positive integer
^^^^^^^^^^^^^^^^
A ``positive integer`` is a whole number that is non-negative.


string
^^^^^^

A ``string`` is a sequence of characters. String fields
should be free of leading or training whitespace.

URI
^^^
A ``URI`` is a Uniform Resource Identifier, conforming to the syntax
specified in `RFC 3986`_.



.. _ISO 8601: https://en.wikipedia.org/wiki/ISO_8601
.. _RFC 3986: https://tools.ietf.org/html/rfc3986
