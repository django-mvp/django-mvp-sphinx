A working form
==============

Some things are easier to try than to read about. This page shows two pages of
the site running right here, each with the code that makes it.

Here each example is stacked, with its code under the page. An example puts its
code beside the page only when the text column is wide enough for both, and
this guide keeps its text to a comfortable reading width. On a site whose
documentation has a wider column, the contact form sits beside its code.

The contact form
----------------

Fill the form in and send it. Leave a field empty first, or write a very short
message, to see what the site says. Nothing you send goes anywhere.

.. live-example:: /examples/contact/
   :title: The contact form

   ../../examples/forms.py
   ../../examples/views.py 12-25
   ../../templates/demo/examples/contact.html

"Start again" puts the form back to how it was when you opened this page.
"Open on its own" takes you to the form at its own address.

An order's status
-----------------

An example doesn't need a form. This one is a page that only shows something,
and its source is the part of one template that draws it. It asks to be
stacked, so its source stays under the page even where the column is wide
enough for both.

.. live-example:: /examples/status/
   :title: An order's status
   :layout: stacked

   ../../templates/demo/examples/status.html 3-13

Using one example never changes the other.
